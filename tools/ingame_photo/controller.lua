-- In-game outfit photos: a Photo Mode camera controller for Script Extender (client context).
-- Send this file's text with bg3_se_eval(context="client"). It enters Photo Mode and installs a Tick handler that
-- reads "<seq> <character uuid> <angle> <dist> <camH> <tgtH>" from Script Extender\bg3photo\cmd.txt, places the Photo
-- Mode camera there and writes "<seq> ok" to bg3photo\ack.txt about 12 frames later. tools/ingame_photo/orbit.ps1
-- writes the commands and captures the window. Angle 0 is in front of the character. Heights are metres above
-- her feet. Tested 2026-12-06 (Derethee on Shadowheart); see docs/developer-handbook.md "In-game outfit photos".
-- Equip the outfit BEFORE sending this: Photo Mode pauses the world, so an equipment change shows only after leaving.
-- After it: the clean view needs PhotoModeWidget.DataContext.PhotoPreviewOn == true (P toggles it, and the setting
-- carries over between sessions: check it, don't press P blindly).
-- Afterwards: PHOTO.stop() removes the handler. It does NOT leave Photo Mode (the toggle command and Esc don't);
-- turn preview off (P) so the panel shows, then click its close button (bg3_click x=1890 y=28 shot=False).
if PHOTO and PHOTO.sub then Ext.Events.Tick:Unsubscribe(PHOTO.sub) end
PHOTO = {last = nil, pending = nil, frames = 0}
local function norm(v) local l = math.sqrt(v[1]^2+v[2]^2+v[3]^2) return {v[1]/l,v[2]/l,v[3]/l} end
local function cross(a,b) return {a[2]*b[3]-a[3]*b[2], a[3]*b[1]-a[1]*b[3], a[1]*b[2]-a[2]*b[1]} end
local function qrot(q, v)
  local x,y,z,w = q[1],q[2],q[3],q[4]
  local ux,uy,uz = v[1],v[2],v[3]
  local tx = 2*(y*uz - z*uy); local ty = 2*(z*ux - x*uz); local tz = 2*(x*uy - y*ux)
  return {ux + w*tx + (y*tz - z*ty), uy + w*ty + (z*tx - x*tz), uz + w*tz + (x*ty - y*tx)}
end
-- The Photo Mode camera looks along its local +Z; a character faces along her local -Z (measured).
local function lookquat(f)
  f = norm(f)
  local r = norm(cross({0,1,0}, f))
  local u = cross(f, r)
  local m00,m01,m02,m10,m11,m12,m20,m21,m22 = r[1],u[1],f[1],r[2],u[2],f[2],r[3],u[3],f[3]
  local tr = m00+m11+m22
  local x,y,z,w
  if tr > 0 then local s = math.sqrt(tr+1)*2 w=0.25*s x=(m21-m12)/s y=(m02-m20)/s z=(m10-m01)/s
  elseif m00>m11 and m00>m22 then local s=math.sqrt(1+m00-m11-m22)*2 w=(m21-m12)/s x=0.25*s y=(m01+m10)/s z=(m02+m20)/s
  elseif m11>m22 then local s=math.sqrt(1+m11-m00-m22)*2 w=(m02-m20)/s x=(m01+m10)/s y=0.25*s z=(m12+m21)/s
  else local s=math.sqrt(1+m22-m00-m11)*2 w=(m10-m01)/s x=(m02+m20)/s y=(m12+m21)/s z=0.25*s end
  return {x,y,z,w}
end
local function hotbar()
  local found
  local function scan(el, depth)
    if found or not el or depth > 6 then return end
    local nm = tostring(el.Name)
    if (nm == "HotBar" or nm == "HudIndicator") and pcall(function() return el.DataContext.TogglePhotoModeOnCommand end)
        and el.DataContext.TogglePhotoModeOnCommand then found = el return end   -- HudIndicator: the controller layout (2026-12-14)
    local n = 0
    pcall(function() n = el.VisualChildrenCount end)
    for i = 1, math.min(n or 0, 40) do scan(el:VisualChild(i), depth + 1) end
  end
  scan(Ext.UI.GetRoot(), 0)
  return found
end
function PHOTO.place(uuid, angle, dist, camH, tgtH)
  local host = Ext.Entity.Get(uuid).Transform.Transform
  local fz = qrot(host.RotationQuat, {0,0,1})
  local front = norm({-fz[1], 0, -fz[3]})
  local a = math.rad(angle)
  local d = {front[1]*math.cos(a) - front[3]*math.sin(a), 0, front[1]*math.sin(a) + front[3]*math.cos(a)}
  local P = {host.Translate[1], host.Translate[2]+tgtH, host.Translate[3]}
  local C = {P[1]+d[1]*dist, host.Translate[2]+camH, P[3]+d[3]*dist}
  local q = lookquat({P[1]-C[1], P[2]-C[2], P[3]-C[3]})
  local cam = Ext.Entity.GetAllEntitiesWithComponent("PhotoModeCameraBehavior")[1]
  if not cam then return false end
  local req = Ext.Entity.GetAllEntitiesWithComponent("PhotoModeCameraTransformRequests")[1].PhotoModeCameraTransformRequests
  req.SetTransform[cam] = {Translate = C, RotationQuat = q, Scale = {1,1,1}}
  return true
end
function PHOTO.stop()
  if PHOTO.sub then Ext.Events.Tick:Unsubscribe(PHOTO.sub) PHOTO.sub = nil end
end
hotbar().DataContext.TogglePhotoModeOnCommand:Execute(nil)
PHOTO.last = Ext.IO.LoadFile("bg3photo/cmd.txt")
PHOTO.sub = Ext.Events.Tick:Subscribe(function()
  PHOTO.frames = PHOTO.frames + 1
  if PHOTO.pending then
    PHOTO.pending.wait = PHOTO.pending.wait - 1
    if PHOTO.pending.wait <= 0 then Ext.IO.SaveFile("bg3photo/ack.txt", PHOTO.pending.seq) PHOTO.pending = nil end
    return
  end
  if PHOTO.frames % 3 ~= 0 then return end
  local s = Ext.IO.LoadFile("bg3photo/cmd.txt")
  if not s or s == PHOTO.last then return end
  PHOTO.last = s
  local seq, uuid, angle, dist, camH, tgtH = s:match("^(%S+)%s+(%S+)%s+(%S+)%s+(%S+)%s+(%S+)%s+(%S+)")
  if not seq then return end
  local ok, res = pcall(PHOTO.place, uuid, tonumber(angle), tonumber(dist), tonumber(camH), tonumber(tgtH))
  PHOTO.pending = {seq = seq .. (ok and res and " ok" or (" fail " .. tostring(res))), wait = 12}
end)
return "photo mode on, controller installed"
