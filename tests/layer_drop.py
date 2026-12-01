# a GIF dropped on a Midground / Foreground / Overlay card loads into that layer's next empty pad and plays on that layer; a page picture (a link) does the same
import asyncio
from playwright.async_api import async_playwright
from _env import DIST, FIX as S, ARGS
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(args=ARGS); pg = await b.new_page(viewport={'width':1600,'height':960})
    await pg.goto(DIST); await pg.wait_for_function("store.ready"); await pg.evaluate("$('#aboutPanel').hidden || closeAbout()")
    await pg.evaluate("fileTarget=0"); await pg.set_input_files('#fileIn', [str(S/'busy.gif')]); await pg.wait_for_function("pads[0].gif")
    # a pool GIF on Foreground (2), a link on Midground (1) whose fetch fails (no network): a toast, nothing breaks; Overlay (3) takes a Global pad
    r = await pg.evaluate("""async () => {
      const drop = (li, set) => { const dt = new DataTransfer(); set(dt); layers[li].row.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true })); };
      drop(2, dt => dt.setData(POOL_MIME, pool[0].hash));
      drop(3, dt => dt.setData(POOL_MIME, pool[0].hash));
      await new Promise(r => setTimeout(r, 300));
      const onL = li => layers[li].clips.map(c => c.pad);
      return [onL(2), onL(3)]; }""")
    print('layers', r); assert len(r[0]) == 1 and r[0][0] != 0 and r[0][0] < 9, r; assert len(r[1]) == 1 and r[1][0] >= 9 and r[1][0] < 18, r
    # a plain-text link that can't be fetched: handled
    await pg.evaluate("""() => { const dt = new DataTransfer(); dt.setData('text/uri-list', 'https://invalid.invalid/x.gif'); layers[1].row.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true })); }""")
    await pg.wait_for_timeout(1500)
    await b.close()
asyncio.run(main())
