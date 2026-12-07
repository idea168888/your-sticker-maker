/* Anonymous free image-to-image service. Photos leave this device only after consent. */
const HORDE = 'https://aihorde.net/api/v2';
const HORDE_HEADERS = { 'apikey': '0000000000', 'Client-Agent': 'YourSticker:1.0:github.com/idea168888', 'Content-Type': 'application/json' };
function hordeStatus(text) { document.getElementById('hordeStatus').textContent = text; }
async function hordeJson(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.message || `服務回應 ${response.status}，請稍後再試。`);
  return data;
}
async function prepareHordeImage(base64) {
  const img = new Image(); img.src = `data:image/*;base64,${base64}`;
  await img.decode();
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 512;
  const ctx = canvas.getContext('2d'); ctx.fillStyle='#fff'; ctx.fillRect(0,0,512,512);
  const scale = Math.min(512/img.naturalWidth,512/img.naturalHeight);
  ctx.drawImage(img,(512-img.naturalWidth*scale)/2,(512-img.naturalHeight*scale)/2,img.naturalWidth*scale,img.naturalHeight*scale);
  return canvas.toDataURL('image/webp', 0.9).split(',')[1];
}
function hordePrompt(prompt) {
  const styleIndex = Number((document.querySelector('input[name="style"]:checked')?.id || 'style-0').split('-')[1]) || 0;
  const styles = ['pixel art', 'hand drawn animation', 'minimal flat illustration', '3D clay illustration', 'delicate watercolor illustration', 'colorful comic illustration', 'retro 8-bit pixel art', 'Japanese woodblock print', 'bright candy colors', 'hand drawn doodle'];
  const action = prompt.match(/doing \*\*(.*?)\*\*/)?.[1] || '';
  const terms = [['跳躍','jumping with raised arms'],['驚訝','surprised face'],['比讚','thumbs up'],['愛心','holding a heart'],['大哭','crying'],['揮手','waving happily'],['發呆','confused expression'],['生氣','angry expression'],['OK','OK hand gesture'],['竊笑','sneaky smile'],['躺','lying down'],['跑','running'],['投降','hands raised'],['害羞','shy face'],['跳舞','dancing'],['疑惑','confused expression'],['墨鏡','wearing sunglasses'],['唱歌','singing'],['呵欠','yawning'],['吃','eating'],['眨眼','winking'],['思考','thinking'],['臉紅','blushing'],['背著','wearing a backpack'],['沙灘','on the beach'],['工作','working'],['雷擊','shocked expression'],['觀察','peeking'],['廚師','wearing a chef hat']];
  const hint = terms.find(([zh]) => action.includes(zh))?.[1] || action;
  return `${hint}, ${styles[styleIndex]}, cute sticker illustration, ${prompt}`;
}
async function freeHordeImage(prompt, image) {
  if (!document.getElementById('hordeConsent').checked) throw new Error('請先勾選同意將照片傳送至 AI Horde 和志願運算者。');
  hordeStatus('正在傳送照片並加入免費生成佇列…');
  const source = await prepareHordeImage(image);
  const payload = { prompt: hordePrompt(prompt) + ' ### blurry, text, watermark, deformed', source_image: source, source_processing:'img2img', params:{steps:10,width:512,height:512,n:1,denoising_strength:0.65}, models:['Dreamshaper'], nsfw:false, censor_nsfw:true, r2:true, slow_workers:true };
  const job = await hordeJson(`${HORDE}/generate/async`, {method:'POST',headers:HORDE_HEADERS,body:JSON.stringify(payload)});
  if (!job.id) throw new Error('服務未提供排隊編號，請稍後重試。');
  const deadline = Date.now() + 10*60*1000;
  while (Date.now() < deadline) {
    await new Promise(resolve => setTimeout(resolve, 5000));
    const state = await hordeJson(`${HORDE}/generate/check/${encodeURIComponent(job.id)}`);
    if (state.faulted) throw new Error('服務未能完成生成，請稍後重試。');
    if (state.done) {
      const result = await hordeJson(`${HORDE}/generate/status/${encodeURIComponent(job.id)}`);
      const generation = result.generations?.[0];
      if (!generation?.img || generation.censored) throw new Error('服務未回傳可用圖片，請調整照片或提示詞再試。');
      const response = await fetch(generation.img);
      if (!response.ok) throw new Error('圖片下載失敗，請重試。');
      const blob = await response.blob();
      const dataUrl = await new Promise((resolve,reject) => {const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=()=>reject(new Error('無法讀取生成圖片。'));reader.readAsDataURL(blob);});
      hordeStatus('生成完成，請確認相似度和背景。');
      return String(dataUrl).split(',')[1];
    }
    hordeStatus(`免費生成排隊中${Number.isFinite(state.queue_position) ? `，目前約第 ${state.queue_position} 位` : ''}；請保持頁面開啟。`);
  }
  throw new Error('排隊逾時，請稍後重試。');
}
