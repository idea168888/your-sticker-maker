"""獨立 AI 子程序；使用公開模型，不使用 API 金鑰。"""
import os
import sys
from pathlib import Path

MODEL = 'stabilityai/stable-diffusion-xl-base-1.0'

def main():
    data = Path(sys.argv[2])
    os.environ['HF_HOME'] = str(data / 'models')
    os.environ['U2NET_HOME'] = str(data / 'models/rembg')
    if sys.argv[1] == '--download':
        from huggingface_hub import snapshot_download
        snapshot_download(MODEL, ignore_patterns=['*.bin', '*.onnx', '*.msgpack', '*.h5', '*.ot', 'onnx/*', 'openvino/*', '*diffusion_pytorch_model.safetensors', '*model.safetensors', 'sd_xl_base_1.0.safetensors', 'sd_xl_base_1.0_0.9vae.safetensors'])
        from rembg import new_session
        new_session('u2net')
        return
    job = Path(sys.argv[1])
    import torch
    from diffusers import AutoPipelineForImage2Image
    from PIL import Image, ImageOps
    if not torch.cuda.is_available():
        raise RuntimeError('未偵測到可用的 NVIDIA CUDA 顯示卡。請更新 NVIDIA 官方驅動後重試。')
    image = ImageOps.exif_transpose(Image.open(job / 'input.png')).convert('RGB')
    image.thumbnail((768, 768))
    image = ImageOps.pad(image, (768, 768), color='white')
    pipeline = AutoPipelineForImage2Image.from_pretrained(MODEL, torch_dtype=torch.float16, variant='fp16', use_safetensors=True, local_files_only=True)
    pipeline.enable_model_cpu_offload()
    pipeline.enable_vae_slicing()
    pipeline.enable_vae_tiling()
    prompt = (job / 'prompt.txt').read_text(encoding='utf-8')
    output = pipeline(prompt=prompt, image=image, strength=0.6, num_inference_steps=25, guidance_scale=6.5, negative_prompt='letters, text, watermark, blurry, distorted face, extra fingers').images[0]
    # 透明背景需真正去背，不能僅在提示詞中聲稱透明。
    from rembg import remove
    output = remove(output)
    output.save(job / 'output.png')

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        if len(sys.argv) > 1 and sys.argv[1] != '--download':
            (Path(sys.argv[1]) / 'error.txt').write_text(str(e), encoding='utf-8')
        raise
