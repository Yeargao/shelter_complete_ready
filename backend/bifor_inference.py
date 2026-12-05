"""BIFOR f(2) adapter, based on upstream 47b27892e0062a31e7ba0c894fa9caec7928172c.

Only staff-verified single-dog RGB crops are accepted. No dog detector,
identity decision, automatic weight download, or production activation.
"""
from dataclasses import dataclass
import hashlib
from io import BytesIO
from pathlib import Path
import re
from bifor_retrieval import EmbeddingSpec, normalize

UPSTREAM = '47b27892e0062a31e7ba0c894fa9caec7928172c'
PREPROCESS = 'rgb-crop-resize224-imagenet-hflip-sum-l2-v1'
DIMENSION = 768
MAX_IMAGE_BYTES = 7_000_000
MAX_PIXELS = 24_000_000
MAX_CHECKPOINT_BYTES = 1_000_000_000

@dataclass(frozen=True)
class VerifiedCrop:
    content: bytes
    # Server-side staff verification, never an unchecked client boolean.
    verified_by: int


def decode_crop(crop):
    from PIL import Image
    if (not isinstance(crop, VerifiedCrop) or type(crop.verified_by) is not int
            or crop.verified_by <= 0 or not isinstance(crop.content, bytes)
            or not 0 < len(crop.content) <= MAX_IMAGE_BYTES):
        raise ValueError('Verified crop required')
    with Image.open(BytesIO(crop.content)) as image:
        if (image.format not in ('JPEG', 'PNG', 'WEBP') or image.mode != 'RGB'
                or getattr(image, 'n_frames', 1) != 1 or min(image.size) < 32
                or image.width * image.height > MAX_PIXELS):
            raise ValueError('Unsupported crop format, mode or dimensions')
        image.load()
        return image.copy()


def build_architecture():
    # Same feature extractor and state_dict keys as upstream Bifor;
    # avoid ImageNet network download because strict checkpoint restores all weights.
    from torch import nn
    from torchvision.models import convnext_small
    class Bifor(nn.Module):
        def __init__(self):
            super().__init__()
            self.feature_extractor = nn.Sequential(*list(convnext_small(weights=None).children())[:-1])
        def forward(self, x):
            return self.feature_extractor(x).squeeze(-1).squeeze(-1)
    return Bifor()


def build_transform():
    from torchvision import transforms
    return transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])


def load_checkpoint(path, expected_sha256):
    """Check trusted digest and deserialize tensors only, on the same open file."""
    import torch
    if not isinstance(expected_sha256, str) or not re.fullmatch(r'[0-9a-f]{64}', expected_sha256):
        raise ValueError('A pinned checkpoint SHA256 is required')
    with Path(path).open('rb') as f:
        digest = hashlib.sha256()
        size = 0
        while chunk := f.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_CHECKPOINT_BYTES:
                raise ValueError('Checkpoint too large')
            digest.update(chunk)
        if digest.hexdigest() != expected_sha256:
            raise ValueError('Checkpoint digest mismatch')
        f.seek(0)
        data = torch.load(f, map_location='cpu', weights_only=True)
    if not isinstance(data, dict):
        raise ValueError('Invalid checkpoint')
    state = data.get('state_dict', data)
    if not isinstance(state, dict) or not state or any(not isinstance(v, torch.Tensor) for v in state.values()):
        raise ValueError('Expected tensor state dict')
    return state


def embedding_batch(model, transform, crops, device='cpu'):
    import torch
    if not 1 <= len(crops) <= 16:
        raise ValueError('Batch size outside 1–16')
    batch = torch.stack([transform(decode_crop(c)) for c in crops]).to(device)
    model.eval()
    with torch.inference_mode():
        features = model(batch) + model(batch.flip(-1))
        if tuple(features.shape) != (len(crops), DIMENSION):
            raise ValueError('Unexpected BIFOR feature shape')
        spec = EmbeddingSpec('temporary', PREPROCESS, DIMENSION)
        return [normalize(row, spec) for row in features.cpu().tolist()]


class BiforInference:
    def __init__(self, checkpoint, expected_sha256, device='cpu'):
        state = load_checkpoint(checkpoint, expected_sha256)
        self.model = build_architecture()
        self.model.load_state_dict(state, strict=True)
        self.model.to(device).eval()
        self.device = device
        self.transform = build_transform()
        self.spec = EmbeddingSpec('bifor-f2:' + expected_sha256, PREPROCESS, DIMENSION)

    def embed(self, crops):
        return embedding_batch(self.model, self.transform, crops, self.device)
