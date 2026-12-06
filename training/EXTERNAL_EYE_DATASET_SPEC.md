# External-eye clinical model — dataset specification

This model is not clinically usable until it is trained on clinician-reviewed,
patient-grouped, consented data and independently validated.

## Required classes

The manifest order must match `backend/app/analysis/catalog.py`:

1. normal
2. conjunctivitis
3. blepharitis
4. scleral_icterus
5. eyelid_disorder
6. chalazion
7. hordeolum
8. entropion
9. ectropion
10. cataract
11. pterygium
12. pinguecula
13. subconjunctival hemorrhage
14. corneal opacity
15. microphthalmia
16. glaucoma_signs
17. coloboma
18. ptosis
19. anisocoria
20. strabismus
21. nystagmus

## Consent and ethics

- Obtain informed consent and institutional approval where required.
- De-identify images and metadata.
- Remove faces, names, medical record numbers, and embedded EXIF text.
- Record license and permitted commercial use explicitly.
- Do not upload identifiable patient images to public datasets or third-party services.
- Keep public demonstration data separate from clinical training data.

## Image requirements

- JPEG or PNG, at least 224×224 pixels.
- Ordinary phone-camera and clinical-camera samples.
- All ages, skin tones, eyelid morphology, lighting conditions, and both eyes.
- Left/right eye and laterality must be labeled.
- Avoid duplicate images of the same patient in training and test splits.
- Use `patient_id` for patient-level grouped splits.

## Expert review

Each image requires at least two independent ophthalmology reviewers or a
prespecified adjudication process. Store:

- reviewer identity or anonymized reviewer ID
- diagnosis label
- confidence
- adjudicated final label
- disagreement reason
- review date

## Manifest

```csv
image_id,label,patient_id,capture_type,expert_agreement
case001,ptosis,patient001,phone_camera,yes
case002,normal,patient002,clinical_camera,reviewed
```

## Minimum validation gate

Do not enable the ONNX model unless an independent ophthalmology review shows:

- held-out patients and devices, never used during training
- sensitivity and specificity per class
- balanced accuracy
- confusion matrix
- calibration and false-negative analysis
- subgroup results for age, skin tone, laterality, and camera type
- no material difference when tested on the target phone camera
- a defined escalation threshold and human-in-the-loop fallback

Until these gates pass, keep `EYE_MODE=demo` or `shadow`; never present mock
colour output as a clinical diagnosis.
