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
