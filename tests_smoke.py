"""GlyphForge app browser smoke and regression tests. Run: pytest -q tests_smoke.py."""
from pathlib import Path
import re
import os
import json
import shutil
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import pytest
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'app/src/main/assets'
SCRIPTS = ('format.js','kitten-sample.js','gif.js','gifexport.js','app.js','music.js','diagnostics.js')

@pytest.fixture(scope=lambda fixture_name,config: 'function' if os.environ.get('GLYPHFORGE_CHROMIUM') else 'session')
def browser():
    with sync_playwright() as p:
        override=os.environ.get('GLYPHFORGE_CHROMIUM')
        executable=override or shutil.which('google-chrome') or shutil.which('chromium')
        args=['--no-sandbox']
        if override: args+=['--disable-gpu','--no-zygote','--single-process']
        b = p.chromium.launch(headless=True, executable_path=executable, args=args)
        yield b
        b.close()

@pytest.fixture(scope='session')
def app_url():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ASSETS)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    yield f'http://127.0.0.1:{server.server_port}/index.html'
    server.shutdown();server.server_close()

@pytest.fixture
def page(browser, app_url):
    pg=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.goto(app_url,wait_until='load')
    pg.wait_for_function('() => typeof GlyphForgeTest !== "undefined"')
    yield pg
    assert not errors, errors
    pg.close()


def test_loaded_and_matrix(page):
    assert page.title().startswith('GlyphForge 0.6')
    assert page.evaluate('GlyphForgeTest.maskCount()')==137
    assert len(page.evaluate('GlyphForgeTest.getState().designs'))>=3
    assert page.locator('#device-status').inner_text().startswith('Браузер')

@pytest.mark.parametrize('tab', ['studio','import','library','rules','scenes','music','ringtone'])
def test_navigation(page,tab):
    page.locator(f'.nav[data-tab="{tab}"]').click()
    assert page.locator(f'#tab-{tab}').evaluate('(el)=>el.classList.contains("current")')

@pytest.mark.parametrize('width,height', [(390,844),(360,760),(1280,900)])
def test_responsive(page,width,height):
    page.set_viewport_size({'width':width,'height':height})
    page.locator('.nav[data-tab="music"]').click()
    assert page.locator('#music-preview').count()==1
    assert page.locator('#music-presets').count()==1


def test_edit_save_and_frames(page):
    page.locator('#project-name').fill('Автотест: пиксель')
    box=page.locator('#grid').bounding_box()
    page.locator('#grid').click(position={'x':box['width']/2,'y':box['height']/2})
    assert int(page.locator('#lit-count').inner_text())>=1
    page.locator('#add-frame').click()
    assert page.locator('#frame-total').inner_text()=='2'
    page.locator('#duration').fill('300')
    page.locator('#duplicate-frame').click()
    assert page.locator('#frame-total').inner_text()=='3'
    page.locator('#delete-frame').click()
    assert page.locator('#frame-total').inner_text()=='2'
    page.locator('#save-design').click()
    ds=page.evaluate('GlyphForgeTest.getState().designs')
    assert any(x['title']=='Автотест: пиксель' and len(x['frames'])==2 for x in ds)

@pytest.mark.parametrize('gif', ['Running-Kitten.gif','Running-Kitten (1).gif'])
def test_gif_import_both_sizes(page,gif):
    page.locator('.nav[data-tab="import"]').click()
    page.locator('#file-media').set_input_files(ROOT/'samples'/gif)
    expect(page.locator('#frame-total')).to_have_text('7',timeout=7000)
    page.locator('#save-design').click()
    d=page.evaluate('GlyphForgeTest.getState().designs[0]')
    assert len(d['frames'])==7
    assert all(len(f['pixels'])==169 for f in d['frames'])
    assert all(sum(bool(x) for x in f['pixels'])>0 for f in d['frames'])


def test_gif_variants_same_pixels(page):
    for gif in ['Running-Kitten.gif','Running-Kitten (1).gif']:
        page.locator('.nav[data-tab="import"]').click()
        page.locator('#file-media').set_input_files(ROOT/'samples'/gif)
        expect(page.locator('#frame-total')).to_have_text('7',timeout=7000)
        page.locator('#save-design').click()
    d=page.evaluate('GlyphForgeTest.getState().designs.slice(0,2)')
    assert len(d[0]['frames'])==len(d[1]['frames'])==7
    assert [[v>0 for v in f['pixels']] for f in d[0]['frames']]==[[v>0 for v in f['pixels']] for f in d[1]['frames']]


def test_import_museum_json_author(page):
    frame=[0]*137
    frame[60]=255
    obj={'v':4,'title':'Авторский кот','frames':[{'d':120,'p':frame}],'meta':{'author':'TestArtist','postId':321}}
    page.locator('.nav[data-tab="library"]').click()
    page.locator('#file-json').set_input_files({'name':'museum.json','mimeType':'application/json','buffer':json.dumps(obj).encode()})
    expect(page.locator('#library-grid')).to_contain_text('TestArtist',timeout=7000)
    assert any(d['meta']['author']=='TestArtist' for d in page.evaluate('GlyphForgeTest.getState().designs') if d.get('meta'))


def test_community_import_gforge(page):
    page.locator('.nav[data-tab="library"]').click()
    page.locator('#file-json').set_input_files(ROOT/'samples'/'Running-Kitten.gforge')
    expect(page.locator('#library-grid .design-card')).to_have_count(4,timeout=7000)
    ds=page.evaluate('GlyphForgeTest.getState().designs')
    assert len(ds)>=4
    assert len(ds[0]['frames'])==7


def test_scene_and_rule(page):
    page.locator('.nav[data-tab="scenes"]').click()
    page.locator('#scene-name').fill('Ночной режим QA')
    page.locator('#add-step').click()
    page.locator('#save-scene').click()
    s=page.evaluate('GlyphForgeTest.getState().scenes')
    assert len(s)==1
    assert len(s[0]['steps'])==2
    page.locator('.nav[data-tab="rules"]').click()
    page.locator('#rule-event').select_option('notification')
    page.locator('#rule-target').select_option('s:'+s[0]['id'])
    page.locator('#rule-package').fill('org.telegram.messenger')
    page.locator('#rule-keyword').fill('срочно')
    page.locator('#add-rule').click()
    r=page.evaluate('GlyphForgeTest.getState().rules')
    assert len(r)==1 and r[0]['app']=='org.telegram.messenger' and r[0]['keyword']=='срочно'
    assert r[0]['target'].startswith('s:')
    assert len(page.evaluate('GlyphForgeTest.buildSceneFrames(GlyphForgeTest.getState().scenes[0])'))>=2


def test_music_templates_and_demo(page):
    page.locator('.nav[data-tab="music"]').click()
    assert len(page.evaluate('GlyphForgeMusicTest.templates'))>=8
    page.locator('#music-demo').click()
    page.wait_for_timeout(360)
    assert 'ДЕМО' in page.locator('#music-preview-state').inner_text()
    assert page.locator('#music-meter-fill').evaluate('el=>el.style.width')!='0%'
    page.locator('#music-preview-stop').click()


def test_music_save_search_import(page):
    page.locator('.nav[data-tab="music"]').click()
    page.locator('#music-title').fill('Мой бас тест')
    page.locator('#music-mode').select_option('art')
    page.locator('#music-save').click()
    assert len(page.evaluate('GlyphForgeTest.getState().musicProfiles'))==1
    page.locator('#music-search').fill('Мой бас тест')
    assert page.locator('#music-presets').inner_text().count('Мой бас тест')>=1
    example={'kind':'glyphforge-music-profile','version':1,'profile':{'title':'Импортированный бит','mode':'wave','sensitivity':2.2}}
    page.locator('#music-import-file').set_input_files({'name':'new.gforgebeat','mimeType':'application/json','buffer':json.dumps(example).encode()})
    page.wait_for_function('() => GlyphForgeTest.getState().musicProfiles.length === 2',timeout=7000)
    assert len(page.evaluate('GlyphForgeTest.getState().musicProfiles'))==2


def test_export_png_and_gif(page):
    with page.expect_download() as d:
        page.locator('#export-gif').click()
    download=d.value
    assert download.suggested_filename.endswith('.gif')
    assert Path(download.path()).stat().st_size>20
    with page.expect_download() as p:
        page.locator('#export-png').click()
    assert p.value.suggested_filename.endswith('.png')


def test_local_state_restore(page):
    page.locator('#project-name').fill('Сохранённый объект')
    page.locator('#save-design').click()
    storage=page.evaluate("localStorage.getItem('glyphforge-state-v1')")
    assert 'Сохранённый объект' in storage
    page.evaluate('localStorage.removeItem("nothing")')


def test_invalid_library_import_no_crash(page):
    page.locator('#file-json').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{invalid'})
    assert 'Ошибка импорта' in page.locator('#toast').inner_text()


def test_music_render_changes_based_on_signal(page):
    page.locator('.nav[data-tab="music"]').click()
    page.locator('#music-mode').select_option('bars')
    off=page.evaluate('''() => {
      GlyphForgeMusicTest.render({rms:0,bands:Array(8).fill(0)},0,0);
      return document.getElementById('music-preview').toDataURL()
    }''')
    on=page.evaluate('''() => {
      GlyphForgeMusicTest.render({rms:0.8,bands:Array(8).fill(0.7)},0.9,1);
      return document.getElementById('music-preview').toDataURL()
    }''')
    assert off!=on

def browser_decodes_video(page, file, mime):
    """Test real metadata decoding, not canPlayType(), which is unreliable on CI."""
    import base64
    encoded=base64.b64encode(file.read_bytes()).decode('ascii')
    return page.evaluate('''async ({encoded,mime}) => {
      const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
      const uri=URL.createObjectURL(new Blob([bytes],{type:mime}));
      const video=document.createElement('video'); video.preload='metadata'; video.muted=true;
      video.src=uri;
      const result=await new Promise(resolve=>{
        const done=ok=>{clearTimeout(timer);resolve(ok)};
        video.onloadedmetadata=()=>done(video.videoWidth>0&&video.duration>0);
        video.onerror=()=>done(false);
        const timer=setTimeout(()=>done(false),4000);
        video.load();
      });
      video.removeAttribute('src');video.load();URL.revokeObjectURL(uri);
      return result;
    }''', {'encoded':encoded,'mime':mime})


def test_video_import_local_mp4(page):
    movie=ROOT/'tests'/'testsrc_2s.mp4'
    if not browser_decodes_video(page,movie,'video/mp4'):
        pytest.skip('CI Chromium lacks a working H.264 MP4 decoder; Android/WebView tested separately')
    page.locator('.nav[data-tab="import"]').click()
    page.locator('#file-media').set_input_files(movie)
    expect(page.locator('#frame-total')).to_have_text('13',timeout=16000)
    assert 'Готово: 13 кадров' in page.locator('#import-result').inner_text()
    page.locator('#save-design').click()
    assert len(page.evaluate('GlyphForgeTest.getState().designs[0].frames'))==13


def test_video_import_local_webm(page):
    movie=ROOT/'tests'/'testsrc_2s.webm'
    assert browser_decodes_video(page,movie,'video/webm'), 'Chromium should support VP8 WebM in CI'
    page.locator('.nav[data-tab="import"]').click()
    page.locator('#file-media').set_input_files(movie)
    expect(page.locator('#frame-total')).to_have_text('13',timeout=16000)
    assert 'Готово: 13 кадров' in page.locator('#import-result').inner_text()
    page.locator('#save-design').click()
    assert len(page.evaluate('GlyphForgeTest.getState().designs[0].frames'))==13


def test_toggle_rule_and_delete(page):
    page.locator('.nav[data-tab="rules"]').click()
    page.locator('#add-rule').click()
    assert page.evaluate('GlyphForgeTest.getState().rules[0].enabled') is True
    page.locator('.rule-item button.pill').click()
    assert page.evaluate('GlyphForgeTest.getState().rules[0].enabled') is False
    page.locator('.rule-item button.danger').click()
    assert len(page.evaluate('GlyphForgeTest.getState().rules'))==0


def test_library_export_and_reimport(page):
    page.locator('.nav[data-tab="library"]').click()
    before=len(page.evaluate('GlyphForgeTest.getState().designs'))
    with page.expect_download() as exp:
        page.locator('#export-all').click()
    item=exp.value
    assert item.suggested_filename=='glyphforge-library.gforge'
    page.locator('#file-json').set_input_files({'name':'library.gforge','mimeType':'application/json','buffer':Path(item.path()).read_bytes()})
    expect(page.locator('#library-grid .design-card')).to_have_count(before*2,timeout=7000)


def test_json_format_roundtrip(page):
    good=page.evaluate('''() => {
      const original=GlyphForgeTest.getState().designs[0];
      const exported=GlyphFormat.exportMuseum(original);
      const decoded=GlyphFormat.normalizeDesign(exported);
      return JSON.stringify(decoded.frames.map(x=>x.pixels)) === JSON.stringify(original.frames.map(x=>x.pixels));
    }''')
    assert good

def test_diagnostics_available_to_phone_user(page):
    page.locator('.nav[data-tab="diagnostics"]').click()
    assert page.locator('#tab-diagnostics.current').count()==1
    page.locator('#run-diagnostics').click()
    assert 'Матрица' in page.locator('#diagnostics-output').inner_text()
    assert '137' in page.locator('#diagnostics-output').inner_text()


def test_phone_navigation_all_tabs_touch_accessible(page):
    page.set_viewport_size({'width':360,'height':740})
    tabs=page.locator('.nav')
    assert tabs.count()==8
    for name in ['studio','import','library','rules','scenes','music','ringtone','diagnostics']:
        el=page.locator(f'.nav[data-tab="{name}"]')
        el.scroll_into_view_if_needed()
        el.click()
        assert page.locator(f'#tab-{name}.current').count()==1




def test_diagnostics_v2_real_format_roundtrip(page):
    page.locator('.nav[data-tab="diagnostics"]').click()
    page.locator('#run-diagnostics').click()
    expect(page.locator('#run-diagnostics')).to_be_enabled(timeout=12000)
    report=json.loads(page.evaluate('GlyphForgeDiagnostics.getReport()'))
    assert report['reportVersion']==2
    by_name={t['name']:t for t in report['tests']}
    for name in ['Glyph Museum JSON: полный цикл','Импорт и экспорт GIF','Преобразование изображения 13×13','Экспорт и импорт JSON','Локальные настройки']:
        assert by_name[name]['status']=='pass', by_name[name]
    assert by_name['Физическое свечение Glyph Matrix']['status']=='untested'
    assert by_name['Импорт видео']['status'] in ('pass','untested')
    s=report['summary']
    assert s['total']==sum(s[k] for k in ['passed','failed','blocked','untested','pending'])
    assert s['pending']==0

def test_diagnostics_missing_permissions_not_success(page):
    page.evaluate("""() => {window.GlyphNative={getDiagnostics:()=>JSON.stringify({mode:'android',appVersion:'0.4.2',sdkInstalled:true,savedLibraryValid:true,downloadsWritable:true,notificationAccess:false,audioPermission:false,callPermission:false,postNotificationPermission:false,checks:[]})}}""")
    report=page.evaluate('GlyphForgeDiagnostics.run()')
    assert report['summary']['blocked']==4
    assert all(t['pass'] is None for t in report['tests'] if t['status']=='blocked')
    assert report['appVersion']=='0.4.2'


def test_all_eight_nav_buttons_fit_real_phone_viewport(page):
    page.add_style_tag(content=(ASSETS/'style.css').read_text(encoding='utf-8'))
    for width in [320,360,420]:
        page.set_viewport_size({'width':width,'height':855})
        assert page.evaluate("""() => [...document.querySelectorAll('.nav')].every(b=>{const r=b.getBoundingClientRect();return r.width>=32&&r.height>=32&&r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})"""), width

def test_export_locked_until_full_diagnostics_finished(page):
    page.evaluate("""() => {window.GlyphNative={getDiagnostics:()=>JSON.stringify({mode:'android',appVersion:'0.4.4',sdkInstalled:true,savedLibraryValid:true,downloadsWritable:true,notificationAccess:false,audioPermission:true,callPermission:true,postNotificationPermission:true,checks:[]}),runFullDiagnostics:t=>{window.diagTestToken=t}}}""")
    page.locator('.nav[data-tab="diagnostics"]').click()
    page.locator('#run-diagnostics').click()
    expect(page.locator('#export-diagnostics')).to_be_disabled()
    expect(page.locator('#share-diagnostics')).to_be_disabled()
    expect(page.locator('#diag-notification-help')).to_be_visible()
    page.evaluate("""() => {for(const group of ['Подключение и передача Glyph SDK','Тестовое уведомление','Аудиовыход Visualizer','Сеть HTTPS и обновления'])window.GlyphDiagnosticResult(window.diagTestToken,group,JSON.stringify([{name:group,status:'untested',detail:'test'}]))}""")
    expect(page.locator('#export-diagnostics')).to_be_enabled(timeout=12000)
    expect(page.locator('#share-diagnostics')).to_be_enabled()
    report=json.loads(page.evaluate('GlyphForgeDiagnostics.getReport()'))
    assert report['fullRun'] is True
    assert report['summary']['pending']==0


@pytest.mark.parametrize('stop_id',['play-preview','stop-preview'])
def test_playback_does_not_edit_pixels_or_frames(page,stop_id):
    page.locator('#project-name').fill('Preview lock')
    page.locator('#add-frame').click()
    grid=page.locator('#grid')
    grid.click(position={'x':260,'y':260})
    before=page.evaluate('GlyphForgeTest.getProject()')
    page.locator('#play-preview').click()
    assert page.evaluate('GlyphForgeTest.isPlaying()')
    assert grid.get_attribute('aria-disabled')=='true'
    expect(page.locator('#preview-lock-status')).to_be_visible()
    expect(page.locator('#clear-frame')).to_be_disabled()
    expect(page.locator('#add-frame')).to_be_disabled()
    expect(page.locator('#duration')).to_be_disabled()
    grid.click(position={'x':300,'y':260},force=True)
    box=grid.bounding_box()
    page.mouse.move(box['x']+230,box['y']+260)
    page.mouse.down()
    page.mouse.move(box['x']+340,box['y']+260,steps=5)
    page.mouse.up()
    assert page.evaluate('GlyphForgeTest.getProject()')==before
    page.locator('#'+stop_id).click()
    assert not page.evaluate('GlyphForgeTest.isPlaying()')
    expect(page.locator('#preview-lock-status')).to_be_hidden()
    expect(page.locator('#clear-frame')).to_be_enabled()
    grid.click(position={'x':300,'y':260})
    assert page.evaluate('GlyphForgeTest.getProject()')!=before

def test_library_preview_is_read_only_and_navigation_unlocks(page):
    page.locator('.nav[data-tab="library"]').click()
    page.locator('#library-grid .design-card').first.get_by_role('button',name='▶',exact=True).click()
    assert page.evaluate('GlyphForgeTest.isPlaying()')
    before=page.evaluate('GlyphForgeTest.getProject()')
    page.locator('#grid').click(position={'x':260,'y':260},force=True)
    assert page.evaluate('GlyphForgeTest.getProject()')==before
    page.locator('.nav[data-tab="library"]').click()
    assert not page.evaluate('GlyphForgeTest.isPlaying()')
    page.locator('#library-grid .design-card').first.get_by_role('button',name='Редакт.',exact=True).click()
    expect(page.locator('#clear-frame')).to_be_enabled()


def test_backup_diagnostic_preserves_data_and_disables_rules(page):
    assert page.evaluate('GlyphBackupDiagnostic()') is True

def test_backup_export_contains_all_categories(page):
    page.locator('.nav[data-tab="library"]').click()
    with page.expect_download() as exp:
        page.locator('#backup-full').click()
    item=exp.value
    backup=json.loads(Path(item.path()).read_text(encoding='utf-8'))
    assert backup['kind']=='glyphforge-backup'
    assert all(k in backup['state'] for k in ('designs','rules','scenes','musicProfiles'))


def test_legacy_library_restore_preserves_disabled_rules(page):
    page.locator('.nav[data-tab="library"]').click()
    design=page.evaluate('GlyphForgeTest.getState().designs[0]')
    payload={'kind':'glyphforge-library','version':1,'designs':[design],'scenes':[{'id':'old-scene','name':'Recovered','steps':[{'assetId':design['id'],'repeat':1,'pause':0}]}],'rules':[{'id':'old-rule','name':'Recovered','event':'notification','target':'s:old-scene','enabled':True}]}
    page.locator('#file-json').set_input_files({'name':'old.gforge','mimeType':'application/json','buffer':json.dumps(payload).encode()})
    page.wait_for_function('() => (GlyphForgeTest.getState().rules.length===1)')
    state=page.evaluate('GlyphForgeTest.getState()')
    assert state['rules'][0]['enabled'] is False
    assert state['rules'][0]['target']=='s:'+state['scenes'][0]['id']
    assert state['scenes'][0]['steps'][0]['assetId'] != design['id']

def test_complete_music_character_catalog(page):
    page.locator('.nav[data-tab="music"]').click()
    assert page.evaluate('GlyphCharacters.ids.length') == 100
    assert page.locator('#music-mode option').count() == 106
    assert page.locator('.music-cover canvas').count() == 12
    assert '108' in page.locator('#music-count').inner_text()
    assert page.locator('#music-page').inner_text() == '1 / 9'
    page.locator('#music-next').click()
    assert page.locator('#music-page').inner_text() == '2 / 9'
    page.locator('#music-category').select_option('animals')
    page.locator('#music-search').fill('Лиса')
    assert page.locator('#music-presets .music-tile').count() == 1
    page.locator('#music-presets button').click()
    assert page.locator('#music-mode').input_value() == 'fox'
    page.locator('#music-save').click()
    assert page.evaluate('GlyphForgeTest.getState().musicProfiles[0].mode') == 'fox'

def test_cat_preview_uses_pose_renderer(page):
    page.locator('.nav[data-tab="music"]').click()
    page.locator('#music-mode').select_option('cat')
    assert page.evaluate("""() => {
        const input={rms:.7,bands:[.6,.6,.4,.4,.4,.5,.5,.5]};
        const render=GlyphForgeMusicTest.render;
        render(input,.8,.42);
        const actual=document.getElementById('music-preview').toDataURL();
        const canvas=document.createElement('canvas');
        canvas.width=document.getElementById('music-preview').width;
        const p=GlyphForgeMusicTest.readForm();
        GlyphMusicAdapter.draw(canvas,GlyphCharacters.render('cat',input.bands,input.rms,.8,.42,p.sensitivity,p.brightness));
        return actual===canvas.toDataURL();
    }""")
