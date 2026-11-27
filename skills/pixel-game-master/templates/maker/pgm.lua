-- Pure Lua gameplay helpers, no UrhoX calls. Lua 5.1-compatible syntax.
local M = {}
local MAX = 2147483647
local function integer(n) return type(n)=='number' and n==math.floor(n) and n>=0 and n<=MAX end
local function copy(t) local r={} for k,v in pairs(t) do r[k]=v end return r end
function M.trade(bag,cost,reward)
  local nextBag=copy(bag)
  for k,v in pairs(bag) do if type(k)~='string' or not integer(v) then return nil,'invalid balance' end end
  for k,v in pairs(cost) do if type(k)~='string' or not integer(v) or (nextBag[k] or 0)<v then return nil,'invalid or insufficient cost' end nextBag[k]=(nextBag[k] or 0)-v end
  for k,v in pairs(reward) do if type(k)~='string' or not integer(v) or not integer((nextBag[k] or 0)+v) then return nil,'invalid reward' end nextBag[k]=(nextBag[k] or 0)+v end
  return nextBag
end
-- Coordinates zero-based top-left, input rows Lua 1-based. Four-neighbor shortest path.
function M.path(grid,sx,sy,tx,ty)
  local h,w=#grid,#(grid[1] or {})
  local function valid(x,y) return integer(x) and integer(y) and x<w and y<h and grid[y+1] and grid[y+1][x+1]==0 end
  if not valid(sx,sy) or not valid(tx,ty) then return nil end
  local start,goal=sy*w+sx,ty*w+tx
  local q,prev,head={start},{[start]=-1},1
  while head<=#q do
    local k=q[head]; head=head+1
    if k==goal then local p={} while k~=-1 do table.insert(p,1,{x=k%w,y=math.floor(k/w)}); k=prev[k] end return p end
    local x,y=k%w,math.floor(k/w)
    for _,d in ipairs({{1,0},{0,1},{-1,0},{0,-1}}) do local a,b=x+d[1],y+d[2]; local n=b*w+a
      if valid(a,b) and prev[n]==nil then prev[n]=k; q[#q+1]=n end
    end
  end
end
function M.frame(cols,fps,elapsed,loop)
  assert(integer(cols) and cols>0 and integer(fps) and fps>0 and type(elapsed)=='number' and elapsed>=0 and elapsed<math.huge)
  local n=math.floor(elapsed*fps); return loop and n%cols or math.min(n,cols-1)
end
function M.rect(grid,col,row)
  local w,h=grid.cell[1],grid.cell[2]; local m,g=grid.margin or 0,grid.spacing or 0
  assert(integer(col) and integer(row) and col<grid.cols and row<grid.rows)
  return {x=m+col*(w+g),y=m+row*(h+g),width=w,height=h}
end
-- Minimal genre kernels; not full V7/V8 port or persistence.
function M.train(player,bag,cost)
  if not integer(player.energy) or player.energy<10 or not integer(player.skill) or player.skill>100 then return nil,'invalid player or tired' end
  local b,e=M.trade(bag,{coin=cost},{}) if not b then return nil,e end
  local p=copy(player); p.energy=p.energy-10; p.skill=math.min(100,p.skill+1); return p,b
end
function M.clear_group(board,x,y)
  local h,w=#board,#(board[1] or {}); local c=board[y+1] and board[y+1][x+1]
  if not c or c==0 then return nil,'empty' end
  local q,seen={{x,y}},{[y*w+x]=true}; local i=1
  while i<=#q do local p=q[i]; i=i+1
    for _,d in ipairs({{1,0},{-1,0},{0,1},{0,-1}}) do local a,b=p[1]+d[1],p[2]+d[2]; local k=b*w+a
      if a>=0 and a<w and b>=0 and b<h and board[b+1][a+1]==c and not seen[k] then seen[k]=true; q[#q+1]={a,b} end
    end
  end
  if #q<2 then return nil,'group too small' end
  local r={} for j=1,h do r[j]=copy(board[j]) end
  for _,p in ipairs(q) do r[p[2]+1][p[1]+1]=0 end
  for a=1,w do local t=h; for b=h,1,-1 do if r[b][a]~=0 then r[t][a]=r[b][a]; t=t-1 end end; for b=t,1,-1 do r[b][a]=0 end end
  return r,#q*#q
end
function M.serve(bag,recipe) return M.trade(bag,recipe.cost,recipe.reward) end
function M.hit(hp,attack,defense)
  assert(integer(hp) and integer(attack) and integer(defense)); return math.max(0,hp-math.max(1,attack-defense))
end
function M.grow(plot,rain)
  assert(integer(plot.age) and integer(plot.days) and plot.days>0)
  local p=copy(plot); if p.watered or rain then p.age=math.min(p.days,p.age+1) end; p.watered=false; return p
end
function M.can_place(grid,x,y,w,h)
  if not (integer(x) and integer(y) and integer(w) and integer(h) and w>0 and h>0) then return false end
  for b=y,y+h-1 do for a=x,x+w-1 do if not grid[b+1] or grid[b+1][a+1]~=0 then return false end end end return true
end
return M
