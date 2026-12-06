# BIFOR and adoption research third-party notices

## BIFOR upstream software

The adapter in `backend/bifor_inference.py` is based on [eugeniodias5/BIFOR at 47b27892e0062a31e7ba0c894fa9caec7928172c](https://github.com/eugeniodias5/BIFOR/tree/47b27892e0062a31e7ba0c894fa9caec7928172c). Preserve the upstream MIT license:

```text
MIT License

Copyright (c) 2025 Eugênio Ribeiro

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

This software license is not evidence of a separate license for externally hosted checkpoint bytes. The uploaded f(2) outer archive contains a single nested f(2).zip, containing only bifor.pth (197942210 bytes); no license file accompanies that checkpoint. The [official site](https://www.lirmm.fr/YT-BB-Dog_Sibetan/) expressly licenses the datasets under CC BY 4.0, not expressly the weights. Do not republish the checkpoint or activate public operational inference without verified authorization for the intended scope.

## Dataset attribution

The official original Sibetan-v1 and YT-BB-Dog-v1 source photos and labels are CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Cite the full authors and original source on the official site above, and the following works:
- Eugênio Dias Ribeiro Neto et al., Background-invariant re-identification of dogs from camera-trap videos in non-controlled environments, Ecological Informatics (2025), https://doi.org/10.1016/j.ecoinf.2025.103547.
- Esteban Real, Jonathon Shlens, Stefano Mazzocchi, Xin Pan, Vincent Vanhoucke, YouTube-BoundingBoxes: A Large High-Precision Human-Annotated Data Set for Object Detection in Video, CVPR 2017, pp. 7464–7473, https://research.google.com/youtube-bb/.

Original selected image bytes and photo hashes are preserved in the isolated showcase seed; display thumbnails are resized/encoded derivatives. Names, breed, sex, age, health, vaccination, deworming, sterilization, intake, resource and eligibility facts are synthetic. Distinct dataset labels are not independent proof of distinct cross-source biological identities. The attribution file accompanies CI database artifacts.

## PetFinder.my AdoptionSpeed XGBoost

The existing model-only archive is used with its original eight-feature encoder, pinned version and hash. No competition training or historical profile rows are redistributed in the new showcase. [Competition rules](https://www.kaggle.com/competitions/petfinder-adoption-prediction/rules) provide for academic research, education and other noncommercial use of competition data; do not infer unrestricted public operational/model deployment rights. Existing model-only archive publication is not evidence of clinical or operational approval. See `research/adoption/README.md` and the active release gate.


## PR27 CLIP and external dog-face research

Pinned [Xenova CLIP ViT-B/32 conversion](https://huggingface.co/Xenova/clip-vit-base-patch32/tree/6ef1ebc8b0766a7a8d11b146462c99cdf74dd22d) labels the repository MIT; original [OpenAI CLIP model card](https://github.com/openai/CLIP/blob/main/model-card.md) states: “Any deployed use case of the model - whether commercial or not - is currently out of scope.” This is a documented intended-use limitation, distinct from a legal license analysis. No production suitability or deployment clearance is inferred. Research-only independent evaluation uses Guillaume Mougeot, *The DogFaceNet datasets*, Zenodo v1 (2024), DOI 10.5281/zenodo.12578449, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), aligned 224-resized face crops, published archive MD5 010c207e202bb499039452aa7363b015. No external photos added to production or committed. Report computed archive SHA256 and selected original-image digests in research artifact; no training or modification of source photos. Citation: Mougeot, Li & Jia, *A Deep Learning Approach for Dog Face Verification and Recognition* (2019).


PR27 independent DogFaceNet evaluation (2026-12-06): run 47609372021, artifact 15969769856. Data archive checksum verified as described above; 80-label heldout face-crop Rank-1 47.5%, recall 70.625%, FNR 29.375%. These measurements do not establish whole-body shelter suitability. Current OpenAI CLIP model remains research-only candidate under the project's deployment gate; the MIT license and model-card intended-use warning are distinct. No production activation or external data redistribution.
