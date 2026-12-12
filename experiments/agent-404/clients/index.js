export async function check(tool,data,group='lab') {
  if (!['lab','wave2'].includes(group) || typeof tool!=='string' || !/^[a-z][a-z0-9_]{0,60}$/.test(tool))
    throw new TypeError('Invalid tool or group');
  const response=await fetch('https://aibitious.com/404/v1/'+group+'/'+tool+'?src=npm',{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),
    signal:AbortSignal.timeout(15000),redirect:'error'
  });
  if(!response.ok) throw new Error('AIBITIOUS 404 HTTP '+response.status);
  return response.json();
}
export const robots=(robots_txt,paths,agent='*')=>check('robots_check',{robots_txt,paths,agent});
