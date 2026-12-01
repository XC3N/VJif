# 0.97: GIF effects (edited at the GIF level of the effects editor since 0.99.50) run on that GIF alone (the GIF next to it is untouched), saved with it, All off clears them
import asyncio
from playwright.async_api import async_playwright
from _env import DIST, ARGS, FIX
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(args=ARGS); pg = await b.new_page(viewport={'width':1600,'height':960})
    await pg.goto(DIST); await pg.wait_for_function("store.ready"); await pg.evaluate("$('#aboutPanel').hidden || closeAbout()")
    for k,(f,key) in enumerate([('red.gif','KeyQ'),('red.gif','KeyW')]):
      await pg.evaluate(f"fileTarget = {k}"); await pg.set_input_files('#fileIn', [str(FIX/f)]); await pg.wait_for_function(f"pads[{k}].gif")
      await pg.keyboard.press(key); await pg.wait_for_timeout(250)
    await pg.evaluate("layers.forEach(L => L.clips.forEach(c => { Object.assign(c, { sx: 1, sy: 1, x: c.pad === 0 ? -480 : 480, y: 0 }); })); [0, 1].forEach(k => { Object.assign(pads[k].gif, { inF: 0, outF: 0, startF: 0 }); rebuildSeq(pads[k].gif); }); selectPad(0); redraw.all = true")
    PX = """(() => { const k = master.width / W, at = x => [...mctx.getImageData(Math.round((W / 2 + x + 60) * k), Math.round(H / 2 * k), 1, 1).data].slice(0, 3); return [at(-480), at(480)]; })()"""
    await pg.wait_for_function(PX.replace('return [at(-480), at(480)];', 'return at(-480)[0] > 150 && at(480)[0] > 150;'), timeout=20000); a = await pg.evaluate(PX)
    await pg.evaluate("fxLvl = 'gif'; syncFxUI(); const i = FXI.colour; fxDown(i); selectFx(i); document.querySelector('#fxStyle [data-v=invert]').click()"); await pg.wait_for_timeout(1500)
    bb = await pg.evaluate(PX)
    st = await pg.evaluate("(() => { const c = pads[0].gif.gfx.colour; return [[c.on, c.amt, c.style], !!JSON.parse(snapshot()).pads[0].gfx, gfxOn(pads[0].gif), !pads[1].gif.gfx]; })()")
    print('before', a, 'after', bb, st)
    assert a[0] == a[1] and abs(bb[0][1] - (0.2 * a[0][1] + 0.8 * (255 - a[0][1]))) < 12 and bb[1] == a[1], (a, bb)   # (Invert at 80 %)
    assert st == [[True, 0.8, 'invert'], True, True, True], st
    await pg.evaluate("$('#fxAllOff').click()"); await pg.wait_for_timeout(1200); c = await pg.evaluate(PX)
    print('all off', c); assert c == a and await pg.evaluate("!gfxOn(pads[0].gif)"), c
    await b.close()
asyncio.run(main())
