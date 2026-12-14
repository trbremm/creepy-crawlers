"""Exercise the actual page, including every saved first move."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport=dict(width=1200,height=880))
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(sys.argv[1] if len(sys.argv) > 1 else (Path(__file__).resolve().parents[1]/'docs/transplant/index.html').as_uri())
    page.set_default_timeout(4000)
    page.locator('#guess button').first.click()
    assert 'Recorded A.' in page.inner_text('#feedback')
    page.select_option('#world','qwen')
    page.click('#guess button:last-child')
    assert 'Recorded 0.' in page.inner_text('#feedback')
    page.click('#injure')
    assert 'key to B' in page.inner_text('#prompt')
    page.click('#heal')
    page.select_option('#goal','1')
    page.click('#swap')
    page.locator('#cells select').first.select_option('?')
    assert 'B=? A=0 Goal=B' in page.inner_text('#prompt')
    page.click('#covered')
    page.click('#guess button:last-child')
    page.click('#truth button:last-child')
    assert 'Score 3.' in page.inner_text('#outcome')
    page.select_option('#world','smol')
    page.click('#guess button:last-child')
    page.click('#truth button:last-child')
    assert 'Asked again' in page.inner_text('#outcome')
    if len(sys.argv) > 2:
        page.screenshot(path=sys.argv[2])
    page.set_viewport_size(dict(width=390,height=844))
    page.click('#reset')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.evaluate("""()=>{
      for(const w of ['smol','qwen'])for(const a of Object.keys(names)){
        el('world').value=w;el('arm').value=a;
        for(let i=0;i<36;i++){
          target=Math.floor(i/9)%2;flip=i>=18;values=['01?'[Math.floor(i/3)%3],'01?'[i%3]];
          update('');const r=data[w][a][i];
          if(el('prompt').textContent!==r.prompt||!el('feedback').textContent.includes('Recorded '+r.action+'.'))return false;
        }
      }return true
    }""")
    page.click('#compare')
    page.click('#guess button:last-child')
    assert 'Recorded 1.' in page.inner_text('#feedback') and 'Qwen chose 1.' in page.inner_text('#feedback')
    assert 'Y=0 X=? Goal=X' in page.inner_text('#prompt')
    page.click('#swap')
    page.click('#guess button:last-child')
    assert 'Recorded X.' in page.inner_text('#feedback') and 'Qwen chose 1.' in page.inner_text('#feedback')
    assert 'X=? Y=0 Goal=X' in page.inner_text('#prompt')
    assert not errors,errors
    browser.close()
    print('Replay and controls passed')
