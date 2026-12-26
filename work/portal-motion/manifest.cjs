// Read the packing metadata. Do not render any models or modify any content in the mod.
const fs = require("fs");
const path = require("path");
const pack = JSON.parse(fs.readFileSync(path.resolve(__dirname,"../../renders/pack.json"),"utf8"));
const rows = [];
for (const [key, data] of Object.entries(pack)) {
  const e = data.e;
  if (!e) continue;
  function add(tag, sp) {
    if(!sp) return;
    const [sx,sy] = sp.shift || [0,0];
    rows.push([key.slice(2)+tag, sp.file, sp.w,sp.h,sx,sy,(sp.scale||.5)*2,sp.cols||sp.frames||1,sp.frames||1].join("|"));
  }
  add(".shade",e.shadow);
  add("",e.file ? e : e.base);
  for(let i=0;i<(e.anims||[]).length;i++) add(".anim"+i,e.anims[i]);
  for(let i=0;i<(e.tint||[]).length;i++) add(".tint"+i,e.tint[i]);
}
fs.writeFileSync(path.resolve(__dirname,"manifest.txt"),rows.join("\n"));
