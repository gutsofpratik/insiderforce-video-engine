/** Frame-addressable choreography. No timers, CSS transitions, random state, or hidden loops. */
export type Crop = {x:number;y:number;width:number;height:number};
export type PlanePose = {x:number;y:number;scale:number;rx:number;ry:number;rz:number;opacity:number};
export const clamp01=(n:number)=>Math.max(0,Math.min(1,n));
export const ease=(frame:number,start:number,duration:number)=>{
  if(!Number.isFinite(duration)||duration<=0)throw new Error('Positive motion duration required');
  const p=clamp01((frame-start)/duration);return p*p*(3-2*p);
};
export const mix=(a:number,b:number,p:number)=>a+(b-a)*p;
export const validCrop=(crop:Crop):Crop=>{
  if(!Object.values(crop).every(Number.isFinite)||crop.width<=0||crop.height<=0||crop.x<0||crop.y<0||crop.x+crop.width>1.00001||crop.y+crop.height>1.00001)throw new Error('Crop must fit the actual source image');
  return crop;
};
export const interpolateCrop=(a:Crop,b:Crop,p:number):Crop=>({x:mix(a.x,b.x,p),y:mix(a.y,b.y,p),width:mix(a.width,b.width,p),height:mix(a.height,b.height,p)});
export const cropGeometry=(sourceWidth:number,sourceHeight:number,width:number,height:number,crop:Crop)=>{
  validCrop(crop);
  if(![sourceWidth,sourceHeight,width,height].every(v=>Number.isFinite(v)&&v>0))throw new Error('Positive media dimensions required');
  const scale=Math.max(width/(crop.width*sourceWidth),height/(crop.height*sourceHeight));
  return {width:sourceWidth*scale,height:sourceHeight*scale,left:(width-crop.width*sourceWidth*scale)/2-crop.x*sourceWidth*scale,top:(height-crop.height*sourceHeight*scale)/2-crop.y*sourceHeight*scale};
};
export const planePose=(frame:number,start:number,duration:number,index:number,count:number,intensity=1):PlanePose=>{
  const p=ease(frame,start+index*4,duration);const offset=index-(count-1)/2;
  return {x:offset*92*p*intensity,y:(1-p)*95+Math.abs(offset)*16*p,scale:mix(.88,1-Math.abs(offset)*.055,p),rx:mix(12*intensity,0,p),ry:mix(-16*intensity,offset*-5*intensity,p),rz:offset*5*p*intensity,opacity:p};
};
/** Choose a focus from supplied semantic anchors, retaining a readable hold between moves. */
export const focusAt=(frame:number,crops:Crop[],anchors:number[],moveFrames=14):Crop=>{
  if(!crops.length)throw new Error('At least one source crop required');
  for(const crop of crops)validCrop(crop);
  let result=crops[0];
  for(let i=1;i<crops.length;i++){
    const start=anchors[i-1];if(start===undefined)break;
    if(frame<start)return result;
    result=interpolateCrop(result,crops[i],ease(frame,start,moveFrames));
    if(frame<start+moveFrames)return result;
  }
  return result;
};
