---
title: Computer Vision, Speech and Multimodal AI
tags: [computer vision, speech, multimodal, ocr, document ai, image generation, voice, audio, video]
audience: [fda, fde]
---

## Computer vision
- Tasks: classification, object detection (YOLO family, DETR, RT-DETR), segmentation (SAM/SAM 2, Mask R-CNN), pose, tracking, OCR, anomaly detection for visual inspection.
- Foundation models: CLIP/SigLIP (image–text embeddings, zero-shot), DINOv2 (features), multimodal LLMs (GPT-4o, Claude, Gemini, Qwen-VL, Llama vision, Pixtral) for open-ended image understanding.
- Edge deployment: ONNX Runtime, TensorRT, OpenVINO, Core ML, TFLite; NVIDIA Jetson.

## Document AI
- Pipeline: OCR + layout analysis + table extraction + key-value extraction + classification.
- Options: Azure AI Document Intelligence, AWS Textract, Google Document AI, Unstructured, Docling, LlamaParse, open OCR (Tesseract, PaddleOCR, docTR), or multimodal LLMs reading page images directly with structured-output schemas.
- Validate extracted fields with business rules; route low-confidence documents to human review.

## Speech and voice
- Speech-to-text: Whisper (open), Deepgram, AssemblyAI, Google, Azure, AWS Transcribe; diarisation (pyannote).
- Text-to-speech: ElevenLabs, OpenAI TTS, Azure Neural TTS, Google, Amazon Polly, open models.
- Voice agents: real-time speech-to-speech models (OpenAI Realtime API, Gemini Live) or cascaded STT → LLM → TTS; key metrics are end-to-end latency (aim < 800 ms), barge-in/interruption handling, turn detection. Platforms: LiveKit, Pipecat, Vapi, Retell, Twilio.

## Generative media
- Image: diffusion models (Stable Diffusion/SDXL/SD3, FLUX, DALL·E/GPT-image, Imagen, Midjourney); control via ControlNet, LoRA, inpainting.
- Video: Sora, Veo, Runway, Kling, open models; audio/music generation.
- Governance: content provenance (C2PA), watermarking (SynthID), likeness and copyright policies.
