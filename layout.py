"""Canvas geometry shared by the runtime and the offline renderer."""
W,H=234,205
TW,TH=68,93
SCALE=.6
SPRITE=(180,134)
ART=((W-SPRITE[0])//2,2)
WAKE_MS=230
# Action, centre, width, height, Chinese and English labels
BUBBLES=(
    ('call',117,144,134,37,'呼叫大王','Call Dot'),
    ('dot',31,137,33,33,'对话','Chat'),
    ('settings',203,137,33,33,'设置','Settings'),
    ('scheduled',117,183,80,28,'定时任务','Schedules'),
    ('calendar',39,176,68,28,'日历','Calendar'),
    ('gmail',195,176,68,28,'Gmail','Gmail'),
)
def bubble_geometry(spec):
    _,x,y,w,h,*_=spec
    return x-w//2,y-h//2,x-w//2+w,y-h//2+h

def art_point(x,y):
    return (x-ART[0])/SCALE,(y-ART[1])/SCALE


