local M=dofile('pgm.lua')
local n=0
local function test(name,fn) fn(); n=n+1; print('PASS '..name) end
test('atomic trade',function() local b={coin=10}; assert(not M.trade(b,{coin=11},{})); assert(b.coin==10); local r=M.trade(b,{coin=3},{tea=2}); assert(r.coin==7 and r.tea==2 and b.coin==10) end)
test('overflow rejected',function() assert(not M.trade({coin=2147483647},{},{coin=1})) end)
test('path',function() local p=M.path({{0,1,0},{0,0,0}},0,0,2,0); assert(#p==5); assert(not M.path({{0,1,0}},0,0,2,0)) end)
test('sprite rect/frame',function() local r=M.rect({cell={64,64},cols=8,rows=4,margin=2,spacing=2},2,1); assert(r.x==134 and r.y==68); assert(M.frame(8,10,1,true)==2 and M.frame(8,10,1,false)==7) end)
test('football training',function() local p,b=M.train({energy=20,skill=99},{coin=10},3); assert(p.energy==10 and p.skill==100 and b.coin==7) end)
test('pixel puzzle',function() local b={{1,2},{1,2}}; local r,s=M.clear_group(b,0,0); assert(s==4 and r[2][1]==0 and b[1][1]==1) end)
test('shop',function() local b=M.serve({tea=1,coin=0},{cost={tea=1},reward={coin=8}}); assert(b.coin==8 and b.tea==0) end)
test('rpg',function() assert(M.hit(20,8,3)==15 and M.hit(3,8,3)==0) end)
test('farm',function() local p=M.grow({age=1,days=2,watered=true},false); assert(p.age==2 and not p.watered) end)
test('city',function() assert(M.can_place({{0,0},{0,1}},0,0,2,1)); assert(not M.can_place({{0,0},{0,1}},0,0,2,2)) end)
print(n..' Lua tests passed')
