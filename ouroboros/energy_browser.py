from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 for w in [390,1280]:
  p=b.new_page(viewport={'width':w,'height':920})
  p.set_default_timeout(5000)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(sys.argv[1]+'metabolism.html')
  p.click('a[href="dial.html"]')
  p.wait_for_selector('#profiles button')
  def check(spent,miss):
   assert p.inner_text('#spent')==format(spent,','),p.inner_text('#note')
   assert p.inner_text('#misses')==miss
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
  p.click('#step');check(65,'1 / 3')
  assert 'No columns' in p.inner_text('#path')
  p.select_option('#fine',label='2000');p.click('#retry');check(786,'0 / 3')
  assert 'Checked 1' in p.inner_text('#path')

  p.click('#profiles button[value="1300"]')
  p.select_option('#price',label='1200');p.click('#retry');check(65,'1 / 3')
  p.select_option('#price',label='950');p.click('#retry');check(1036,'0 / 3')
  p.select_option('#price',label='700')
  p.click('#profiles button[value="80"]');p.click('#retry');check(64,'1 / 3')
  p.select_option('#clock',index=0);p.click('#retry');check(76,'1 / 3')
  p.click('#profiles button[value="0"]');p.click('#retry');check(0,'0 / 0')
  p.click('#profiles button[value="4"]');p.click('#retry');check(4,'1 / 3')
  p.select_option('#price',label='200')
  p.click('#profiles button[value="300"]');p.click('#retry');check(286,'0 / 3')
  p.click('#reset');p.click('#run');p.get_by_text('0 / 3',exact=True).wait_for();p.click('#run')
  p.click('a[href="lab.html#profiles"]')
  p.wait_for_selector('#sweep tr')
  assert '238,768' in p.inner_text('#sweep')
  p.select_option('#timing',index=0)
  assert '502,032' in p.inner_text('#sweep')
  p.select_option('#penalty',label='2000')
  assert '775,664' in p.inner_text('#sweep')
  p.click('#profiles a')
  p.wait_for_selector('#profiles button')
  assert not errors,errors
  print(w,'all passed')
