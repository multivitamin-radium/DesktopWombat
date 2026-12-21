from pathlib import Path
import sys
HERE = Path(__file__).resolve().parents[1] / 'app'
sys.path.insert(0, str(HERE))
from types import SimpleNamespace
from unittest.mock import Mock, patch
import math
import runpy
import tempfile
import unittest
from animation import params, POSES, COUNTS,art,hind_pose,resting
import voice
from layout import ART, SCALE, SPRITE, W, H, TW, TH, WAKE_MS
from language import load, save, load_delay, save_delay


UI=runpy.run_path(str(HERE/'Wombat.pyw'))

class RenderTests(unittest.TestCase):
    def test_assets_are_complete_retina_independent_pngs(self):
        for pose,n in COUNTS.items():
            self.assertEqual(len(list((HERE/'sprites').glob(pose+'*.png'))),n)
            for i in range(n):
                raw=(HERE/'sprites'/f'{pose}{i:02d}.png').read_bytes()
                self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
                self.assertEqual((int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big')),SPRITE)
        self.assertEqual((W,H),(234,205))
        self.assertEqual((TW,TH),(68,93))
        for side in ['rest','rest_left']:
            raw=(HERE/'sprites'/(side+'.png')).read_bytes()
            self.assertEqual((int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big')),(TW,TH))

    def test_hop_crouches_takes_off_tucks_and_lands(self):
        self.assertEqual(params('hop',0)['up'],0)
        self.assertGreater(params('hop',.13)['sx'],1.08)
        self.assertLess(params('hop',.13)['sy'],.9)
        self.assertGreater(params('hop',.48)['up'],34)
        self.assertGreater(params('hop',.48)['tuck'],9)
        self.assertLess(params('hop',.84)['sy'],.85)
        self.assertAlmostEqual(params('hop',1)['sy'],1)
        self.assertAlmostEqual(params('hop',1)['up'],0)

    def test_other_poses_have_independent_secondary_motion(self):
        self.assertLess(params('nuzzle',.47)['head'],-4)
        self.assertGreater(params('nuzzle',.47)['ear'],7)
        self.assertGreater(params('peek',.5)['peek'],.95)
        self.assertEqual(params('peek',0)['peek'],0)
        self.assertGreater(params('doze',.50)['nod'],7)
        self.assertLess(params('doze',.50)['sy'],.94)
        for p in POSES:
            self.assertNotEqual(art(p,0),art(p,.49))

    def test_scratches_with_the_hind_paw_four_times(self):
        n=COUNTS['scratch']
        sequence=[params('scratch',i/(n-1)) for i in range(n)]
        self.assertEqual(hind_pose(sequence[0]),hind_pose(sequence[-1]))
        peaks=[i for i in range(1,n-1) if sequence[i]['beat']>
               max(sequence[i-1]['beat'],sequence[i+1]['beat'])]
        self.assertEqual(len(peaks),4)
        for i in peaks:
            x,y,length,angle=hind_pose(sequence[i])
            self.assertTrue(60 < angle <= 64)
            self.assertLess(y+length*math.cos(math.radians(angle)),145)
            self.assertEqual(sequence[i]['tuck'],0)
            self.assertEqual(sequence[i]['up'],0)

    def test_rub_has_five_hip_slides_against_a_fixed_stump(self):
        n=COUNTS['rub']
        seq=[params('rub',i/(n-1)) for i in range(n)]
        self.assertEqual(seq[0]['prop'],0)
        self.assertEqual(seq[-1]['prop'],0)
        peaks=[i for i in range(1,n-1) if seq[i]['wag']<0 and seq[i-1]['wag']>seq[i]['wag']<=seq[i+1]['wag']]
        self.assertEqual(len(peaks),5)
        for p in seq:
            self.assertTrue(-6<=p['wag']<=5)
            self.assertLessEqual(abs(p['head']),3)
            self.assertLessEqual(abs(p['nod']),3)
            self.assertEqual((p['sx'],p['sy']),(1,1))
        for i in peaks:
            self.assertEqual(seq[i]['prop'],1)
            self.assertLess(seq[i]['wag'],-5.5)
            self.assertEqual(hind_pose(seq[i])[3],0)

    def test_rump_animations_settle_and_never_clip_the_paws(self):
        for name in ('scratch','rub'):
            for t in (0,1):
                p=params(name,t)
                self.assertAlmostEqual(p['lift'],0)
                self.assertAlmostEqual(p['wag'],0)
                self.assertAlmostEqual(p['nod'],0)
            for i in range(COUNTS[name]):
                p=params(name,i/(COUNTS[name]-1))
                x,y,length,angle=hind_pose(p)
                self.assertTrue(0 <= angle <= 64)
                x-=length*math.sin(math.radians(angle))
                y+=length*math.cos(math.radians(angle))
                self.assertTrue(25<x<275 and 25<y<200)

    def test_sleeping_paws_have_short_black_nails(self):
        import xml.etree.ElementTree as ET
        svg=ET.fromstring(resting())
        tips=svg.findall(".//{*}g[@fill='#100e10']")
        self.assertEqual(len(tips),2)
        for paw in tips:
            self.assertEqual(len(paw),3)
            self.assertTrue(all(3.5<=float(nail.get('rx'))<=4 and 2<=float(nail.get('ry'))<=2.5 for nail in paw))
        self.assertNotIn('fill="url(#claw)"',resting())


    def test_active_paws_have_three_curved_front_claws(self):
        import xml.etree.ElementTree as ET
        def nails(svg):
            return [[tip.attrib for tip in paw] for paw in
                    ET.fromstring(svg).findall(".//{*}g[@fill='#100e10']")]
        for pose in COUNTS:
            paws=nails(art(pose,.42))
            self.assertEqual(len(paws),4)
            for paw in paws:
                self.assertEqual(len(paw),3)
                self.assertTrue(all(tip['d'].startswith('M-') and 'Q' in tip['d'] for tip in paw))

    def test_doze_is_a_small_nod(self):
        p=params('doze',.6)
        self.assertEqual((p['tilt'],p['tuck'],p['lean']),(0,0,0))
        self.assertEqual((p['head'],p['nod'],p['blink']),(-6,10,1))

    def test_sleep_preference(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'sleep.json'
            self.assertEqual(load_delay(path),3)
            save_delay(6,path)
            self.assertEqual(load_delay(path),6)
            with self.assertRaises(ValueError):
                save_delay(0,path)
            path.write_text('true')
            self.assertEqual(load_delay(path),3)

    def test_link_is_local_and_strict(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'dot.json'
            good='https://chatgpt.com/dots/example_123~abc'
            self.assertEqual(voice.load(path),voice.HOME)
            voice.bind(good,path)
            self.assertEqual(voice.load(path),good)
            for bad in [good+'?token=foo',good+'/../foo',good+' --foo',good+'#fragment',
                        good.replace('.com','.com.invalid'),good.replace('https','http')]:
                with self.assertRaises(ValueError):
                    voice.bind(bad,path)
                self.assertEqual(voice.load(path),good)
            voice.bind('',path)
            self.assertEqual(voice.load(path),voice.HOME)

    def test_check_never_invokes_a_call(self):
        if voice.os.name!='nt':
            self.skipTest('Windows app mode')
        with patch.object(voice,'edge_path',return_value='msedge.exe'), patch.object(voice.subprocess,'run') as run, patch.object(Path,'is_file',return_value=True):
            url='https://chatgpt.com/dots/test_123'
            run.return_value.returncode=3
            self.assertEqual(voice.open_dot(url,call=True,check=True),'ready')
            self.assertEqual(run.call_args.args[0][-1],'check')
            run.return_value.returncode=2
            self.assertEqual(voice.open_dot(url,call=True),'manual')
            self.assertEqual(run.call_args.args[0][-1],'call')
            voice.open_dot(url)
            self.assertEqual(run.call_args.args[0][-1],'chat')

    def test_menu_art(self):
        for key,_,_,w,h,*_ in UI['BUBBLES']:
            for locale in ('zh','en'):
                for hover in (0,1):
                    raw=(HERE/'sprites'/f'ui_{key}_{locale}{hover}.png').read_bytes()
                    self.assertEqual((int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big')),(w,h))

    def test_language_preferences_round_trip(self):
        with tempfile.TemporaryDirectory() as root:
            dst=Path(root)/'language.json'
            self.assertEqual(load(dst),'zh')
            save('en',dst); self.assertEqual(load(dst),'en')
            save('zh',dst); self.assertEqual(load(dst),'zh')

    def test_other_users_get_general_dots_shortcut(self):
        self.assertEqual(UI['load_links']()['dot'],'https://chatgpt.com/dots')

class InteractionTests(unittest.TestCase):
    def setUp(self):
        self.clock=[10.]
        root=Mock()
        root.winfo_pointerxy.return_value=(0,0)
        root.winfo_screenwidth.return_value=1280
        root.winfo_screenheight.return_value=800
        self.root=root
        desktop=UI['desktop']
        tk=UI['tk']
        for p in (patch.multiple(desktop,IS_WINDOWS=False,work_area=lambda _:(0,0,1280,800),
                      fullscreen_in_front=Mock(return_value=False),set_passive=Mock(),activate=Mock()),
                  patch.multiple(tk,Canvas=lambda *_a,**_kw:Mock(),PhotoImage=lambda **kw: kw['file']),
                  patch.object(UI['language'],'load_delay',return_value=3),
                  patch.object(UI['language'],'load',return_value='zh')):
            p.start()
            self.addCleanup(p.stop)
        self.x=UI['Wombat'](root,UI['load_links'](),lambda:self.clock[0])
        self.x.toggle(True)
        self.x.draw_bubbles=Mock()
        self.x.peek=Mock(side_effect=lambda name:name)
        timer=patch.object(desktop,'frame_timer')
        timer.start()
        self.addCleanup(timer.stop)

    def event(self,x,y,dx=100,dy=100):
        return SimpleNamespace(x=x,y=y,x_root=x+dx,y_root=y+dy)
    def touch(self,x,y):
        return self.event(ART[0]+x*SCALE,ART[1]+y*SCALE)

    def test_hover_wakes_without_focus_and_click_does_not_open(self):
        x=self.x
        x.toggle(False)
        self.root.winfo_pointerxy.return_value=(x.xy[0]+12,x.xy[1]+16)
        x.press(self.event(12,16))
        x.release(self.event(12,16))
        self.assertFalse(x.opened)
        x.hover(self.event(12,16))
        self.root.after.assert_called_with(WAKE_MS,x.wake)
        x.leave(None)
        self.assertIsNone(x.wake_timer)
        x.hover(self.event(12,16))
        x.wake()
        self.assertTrue(x.opened)
        UI['desktop'].activate.assert_not_called()
        x.c.focus_set.assert_not_called()
        self.clock[0]+=3.2
        x.loop()
        self.assertFalse(x.opened)
        self.assertTrue(x.needs_exit)
        x.hover(self.event(12,16))
        self.assertIsNone(x.wake_timer)

    def test_both_resting_poses_are_flush_and_clear_of_actions(self):
        x=self.x
        for side in ('left','right'):
            x.side=side
            x.toggle(False)
            self.assertEqual(x.xy[0],0 if side=='left' else 1280-TW)
            bottom=x.xy[1]+TH
            x.toggle(True)
            for spec in UI['BUBBLES']:
                self.assertLessEqual(bottom,x.xy[1]+UI['bubble_geometry'](spec)[1])

    def test_fullscreen_overrides_hover_and_expanded_state(self):
        UI['desktop'].fullscreen_in_front.return_value=True
        self.clock[0]+=1
        self.x.loop()
        self.assertTrue(self.x.hidden)
        self.assertFalse(self.x.opened)
        self.x.wake()
        self.assertFalse(self.x.opened)

    def test_fullscreen_cancels_pending_hover_and_returns_to_sleep(self):
        x=self.x
        x.toggle(False)
        self.root.winfo_pointerxy.return_value=(x.xy[0]+35,x.xy[1]+45)
        x.hover(self.event(35,45))
        self.assertIsNotNone(x.wake_timer)
        UI['desktop'].fullscreen_in_front.return_value=True
        self.clock[0]+=.4
        x.loop()
        self.assertTrue(x.hidden)
        self.assertIsNone(x.wake_timer)
        UI['desktop'].fullscreen_in_front.return_value=False
        self.clock[0]+=.4
        x.loop()
        self.assertFalse(x.hidden)
        self.assertFalse(x.opened)

    def test_fullscreen_interrupts_a_rub_without_leaking_timer(self):
        x=self.x
        x.rump_index=1
        x.pet('scratch')
        self.assertEqual(x.pose,'rub')
        UI['desktop'].fullscreen_in_front.return_value=True
        self.clock[0]+=.4
        x.loop()
        self.assertTrue(x.hidden)
        self.assertFalse(x.opened)
        self.assertFalse(x.fast_timer)

    def test_hover_does_not_interrupt_motion_or_menu(self):
        x=self.x
        x.sleep_delay=1
        x.pet('scratch')
        self.clock[0]+=1.2
        x.loop()
        self.assertTrue(x.opened)
        self.clock[0]+=1
        x.modal=True
        x.loop()
        self.assertTrue(x.opened)
        x.modal=False
        x.loop()
        self.assertFalse(x.opened)
    def test_pills_are_disjoint_and_corners_not_clickable(self):
        X=self.x
        for spec in UI['BUBBLES']:
            key,x,y,*_=spec
            self.assertEqual(X.target(x,y),key)
            a,b,c,d=UI['bubble_geometry'](spec)
            self.assertIsNone(X.target(a+1,b+1))
        self.assertIsNone(X.target(240,100))

    def test_passive_hover_stationary_does_not_pet(self):
        X=self.x
        for i in range(20):
            self.clock[0]+=.03
            X.hover(self.touch(90,122))
        self.assertEqual(X.pose,'idle')
        self.assertEqual(X.pose_index,0)

    def test_head_stroke_triggers_motion_without_a_button(self):
        X=self.x
        for i in range(11):
            self.clock[0]+=.04
            X.hover(self.touch(100+19*math.sin(i*.72),122))
        self.assertEqual(X.pose,'nuzzle')
        self.assertEqual(X.pose_index,1)
        self.assertFalse(X.pet()) # cooldown prevents stutter
        for p in ('peek','hop','doze','nuzzle'):
            self.clock[0]+=1.75
            self.assertTrue(X.pet())
            self.assertEqual(X.pose,p)

    def test_rump_stroke_scratch_is_separate_from_head_cycle(self):
        X=self.x
        for i in range(11):
            self.clock[0]+=.04
            X.hover(self.touch(220+19*math.sin(i*.72),122))
        self.assertEqual(X.pose,'scratch')
        self.assertEqual(X.pose_index,0)
        self.assertFalse(X.pet('scratch'))
        self.clock[0]+=1.75
        self.assertTrue(X.pet('scratch'))
        self.assertEqual(X.pose,'rub')
        self.clock[0]+=2.2
        self.assertTrue(X.pet('scratch'))
        self.assertEqual(X.pose,'scratch')
        self.assertEqual(X.pose_index,0)

    def test_unlinked_call_only_opens_binding_dialog(self):
        self.x.dot=voice.HOME
        self.x.link_dialog=Mock()
        with patch.object(voice,'open_dot') as launch:
            self.x.choose('call')
            self.x.link_dialog.assert_called_once()
            launch.assert_not_called()

    def test_call_requires_matching_press_and_release(self):
        self.x.choose=Mock()
        spec=UI['BUBBLES'][0]
        self.x.press(self.event(spec[1],spec[2]))
        self.x.release(self.event(10,20))
        self.x.choose.assert_not_called()
        self.x.press(self.event(spec[1],spec[2]))
        self.x.release(self.event(spec[1],spec[2]))
        self.x.choose.assert_called_once_with('call')

    def test_click_coos_only_when_enabled(self):
        x=self.x
        with patch.object(UI['sound'],'play') as play:
            for x.coo in (True,False):
                x.press(self.event(95,80))
                x.release(self.event(95,80))
            play.assert_called_once_with()

    @patch.object(UI['sound'],'play')
    def test_drag_does_not_play_pet_animation(self,play):
        X=self.x
        X.press(self.event(95,80))
        X.drag_move(self.event(85,79,dx=-900))
        X.release(self.event(85,79,dx=-900))
        play.assert_not_called()
        self.assertEqual(X.side,'left')
        self.assertEqual(X.pose,'idle')

    def test_language_switch_preserves_expanded_state(self):
        X=self.x
        with patch.object(UI['language'],'save') as save_mock:
            X.choose('language')
            save_mock.assert_called_once_with('en')
        self.assertEqual(X.locale,'en')
        self.assertTrue(X.opened)

    def test_menu_callback_after_popup_closes_refreshes_layer(self):
        x=self.x
        x.layer=Mock()
        menu=Mock()
        with patch.object(UI['tk'],'Menu',return_value=menu), \
             patch.object(UI['tk'],'IntVar'),patch.object(UI['language'],'save') as save_mock:
            x.context()
            menu.destroy.assert_not_called()
            menu.add_command.call_args_list[0].kwargs['command']()
            save_mock.assert_called_once_with('en')
            self.assertEqual(x.notice,'English selected')
            x.layer.present.assert_called_with(x,force=True)
            x.context()
            menu.destroy.assert_called_once()
            self.assertEqual(menu.add_command.call_args_list[3].kwargs['label'],'Switch to 中文')

    def test_resting_language_feedback_does_not_wake_pet(self):
        x=self.x
        x.toggle(False)
        with patch.object(UI['language'],'save'):
            x.choose('language')
        self.assertFalse(x.opened)
        self.assertEqual(x.language_badge,'English')
        self.clock[0]+=2
        x.loop()
        self.assertIsNone(x.language_badge)
        self.assertFalse(x.opened)

if __name__=='__main__':unittest.main(verbosity=2)


