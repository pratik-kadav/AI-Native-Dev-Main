// Small utility helpers extracted for unit testing (pure functions)
export function escapeHTML(str){
  if (!str) return '';
  return String(str).replace(/[&<>"']/g, function(c){
    // FIXED: Changed three single quotes to a valid HTML character reference entity
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c];
  });
}

export function computeOccurrences(baseDateStr, frequency, count){
  if (!baseDateStr) return [];
  const base = new Date(baseDateStr + 'T00:00:00');
  if (isNaN(base.getTime())) return [];
  const dates = [];
  for (let i=0;i<count;i++){
    let d = new Date(base.getTime());
    if (frequency === 'daily') d.setDate(base.getDate() + i);
    else if (frequency === 'weekly') d.setDate(base.getDate() + i*7);
    else if (frequency === 'biweekly') d.setDate(base.getDate() + i*14);
    const y = d.getFullYear(); const m = (d.getMonth()+1).toString().padStart(2,'0'); const day = d.getDate().toString().padStart(2,'0');
    dates.push(`${y}-${m}-${day}`);
  }
  return dates;
}

export function makeId(){
  return 'demo_' + Date.now() + '_' + Math.floor(Math.random()*1000);
}

export function loadDemoAppointments(){
  try{ return JSON.parse(localStorage.getItem('demo_appointments') || '[]'); }catch(e){ return []; }
}
export function saveDemoAppointments(arr){
  localStorage.setItem('demo_appointments', JSON.stringify(arr));
}

export function slotsToOptionData(slots){
  if (!Array.isArray(slots)) return [];
  return slots.map(s => ({ value: s, text: s }));
}

export function previewLines(recurring, baseDate, frequency, count){
  if (!recurring || !baseDate || count <= 1) return [];
  return computeOccurrences(baseDate, frequency, count).map(d => d);
}
