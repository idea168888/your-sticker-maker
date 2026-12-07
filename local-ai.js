/* 使用本機 AI；不使用 Gemini、付費 API 或雲端圖片服務。 */
let nativeStatus;
async function localRequest(path, data) {
  if (!window.pywebview?.api) throw new Error('請下載 Windows 桌面版後開啟。本頁不會把照片送往雲端，也沒有內建雲端生成額度。');
  const result = await window.pywebview.api.request(path, data || {});
  if (result.error) throw new Error(result.error);
  return result;
}
analyzeImageForPrompt = async function () {
  return document.getElementById('customCharacterInput').value.trim() || '保留照片人物的臉型、五官、髮型、服裝與主要外觀特徵';
};
callGeminiImageEditing = async function(prompt, image) {
  if (window.pywebview?.api) { const result = await localRequest('generate', {prompt, image}); return result.image; }
  try { return await freeHordeImage(prompt, image); } catch(e) { hordeStatus('生成未完成：' + e.message); throw e; }
};
async function updateNativeStatus() {
  if (!nativeStatus) return;
  if (!window.pywebview?.api) {
    nativeStatus.querySelector('p').textContent = '這是桌面版的頁面預覽。免費 AI 在 Windows 電腦內執行；請下載桌面版。不需要 API 金鑰。';
    return;
  }
  try {
    const s = await localRequest('status');
    nativeStatus.querySelector('p').textContent = s.message;
    nativeStatus.querySelector('button').disabled = s.busy || s.ready;
    nativeStatus.querySelector('button').textContent = s.ready ? '本機 AI 已就緒' : s.busy ? '正在準備，請稍候…' : '首次準備免費 AI';
  } catch(e) { nativeStatus.querySelector('p').textContent = e.message; }
}
async function prepareLocalAI() {
  try { await localRequest('prepare'); await updateNativeStatus(); }
  catch(e) { showCustomAlert(e.message); }
}
function initNativeStatus() {
  if (!window.pywebview?.api || nativeStatus) return;
  document.getElementById('hordeNotice')?.setAttribute('hidden', '');
  nativeStatus = document.createElement('section');
  nativeStatus.className = 'local-ai-status';
  nativeStatus.innerHTML = '<p role="status" aria-live="polite">正在確認本機 AI…</p><button type="button">首次準備免費 AI</button><a href="https://github.com/idea168888/your-sticker-maker/releases/latest" target="_blank" rel="noopener">下載 Windows 桌面版</a><details><summary>首次使用說明</summary><p>程式與本機生成不收費，不需要金鑰。首次需要網路下載 Python、AI 套件與 SDXL 模型，請預留約 25 GB 空間與下載時間。照片只在本機處理。AI 重繪的相似度及透明背景需檢查，不能保證每次相同。</p></details>';
  nativeStatus.querySelector('button').addEventListener('click', prepareLocalAI);
  document.getElementById('appContainer').before(nativeStatus);
  updateNativeStatus();
  setInterval(updateNativeStatus, 2000);
}
window.addEventListener('load', initNativeStatus);
window.addEventListener('pywebviewready', initNativeStatus);
