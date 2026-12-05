"""Pinned CLIP vision-only ONNX research candidate; no fallback or network I/O."""
import hashlib
from io import BytesIO
from pathlib import Path
import time

from clip_index import ClipSpec, normalize

REPOSITORY = "Xenova/clip-vit-base-patch32"
REVISION = "6ef1ebc8b0766a7a8d11b146462c99cdf74dd22d"
WEIGHT_SHA256 = "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"
SPEC = ClipSpec("openai-clip-vit-b32-onnx-int8:" + WEIGHT_SHA256,
                "clip-rgb-exif-bicubic-short224-center224-singleton-v2", 512)
MEAN = (0.48145466, 0.4578275, 0.40821073)
STD = (0.26862954, 0.26130258, 0.27577711)
MAX_PIXELS = 4_000_000
MAX_BYTES = 5 * 1024 * 1024


def digest_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def preprocess(raw):
    import numpy as np
    from PIL import Image, ImageOps
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("Invalid CLIP image bytes")
    with Image.open(BytesIO(raw)) as original:
        if original.format not in ("JPEG", "PNG", "WEBP") or original.width * original.height > MAX_PIXELS:
            raise ValueError("Invalid or oversized CLIP image")
        image = ImageOps.exif_transpose(original).convert("RGB")
        w, h = image.size
        if min(w,h) <= 0 or max(w,h) * 224 // min(w,h) > 4096:
            raise ValueError("Unsupported image aspect ratio")
        size = (224, h * 224 // w) if w <= h else (w * 224 // h, 224)
        image = image.resize(size, Image.Resampling.BICUBIC)
        left, top = (size[0]-224)//2, (size[1]-224)//2
        image = image.crop((left, top, left+224, top+224))
        x = np.asarray(image, dtype=np.float32) / np.float32(255)
    x = (x - np.asarray(MEAN,dtype=np.float32)) / np.asarray(STD,dtype=np.float32)
    return np.ascontiguousarray(x.transpose(2,0,1))


class ClipOnnx:
    """One session scoped to caller/worker; never retains or returns image bytes."""
    spec = SPEC

    def __init__(self, path):
        path = Path(path).resolve()
        if not path.is_file() or not 0 < path.stat().st_size < 100*1024*1024:
            raise ValueError("Missing or oversized CLIP model")
        if digest_file(path) != WEIGHT_SHA256:
            raise ValueError("CLIP weight digest mismatch")
        import onnxruntime as ort
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        opts.enable_cpu_mem_arena = False
        opts.enable_mem_pattern = False
        opts.add_session_config_entry("session.disable_prepacking","1")
        start = time.perf_counter()
        self.session = ort.InferenceSession(str(path), sess_options=opts,
                                            providers=["CPUExecutionProvider"])
        self.load_seconds = time.perf_counter() - start
        self.ort_version = ort.__version__
        inputs = self.session.get_inputs()
        outputs = {o.name:o for o in self.session.get_outputs()}
        if len(inputs)!=1 or inputs[0].name!="pixel_values" or inputs[0].type!="tensor(float)":
            raise ValueError("Unexpected CLIP input")
        if "image_embeds" not in outputs or outputs["image_embeds"].shape[-1]!=SPEC.dimension:
            raise ValueError("Unexpected CLIP projected embedding output")
        self.inference_calls = 0

    def _native_batch(self, images):
        """Diagnostic only for multi-image batches; dynamic quantization may depend on batch context."""
        import numpy as np
        if not 1 <= len(images) <= 4:
            raise ValueError("CLIP batch outside research limit")
        x = np.stack([preprocess(raw) for raw in images])
        values = self.session.run(["image_embeds"], {"pixel_values":x})[0]
        self.inference_calls += 1
        if values.shape != (len(images), SPEC.dimension):
            raise ValueError("Invalid CLIP model output shape")
        return [normalize(v, SPEC) for v in values]

    def embed(self, images):
        """Public inference contract: isolate every image in the same native batch shape.
        
        Callers may group work to bound memory and amortize loading, but a dynamic
        quantized activation must never change because unrelated photos share a batch.
        """
        if not 1 <= len(images) <= 4:
            raise ValueError("CLIP batch outside research limit")
        return [self._native_batch([raw])[0] for raw in images]
