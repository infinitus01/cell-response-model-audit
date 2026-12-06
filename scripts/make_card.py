"""Build the share card (Pillow + Noto Sans CJK TC)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import csv,os
root=Path(__file__).resolve().parents[1]
im=Image.new('RGB',(1600,1000),'#091622')
d=ImageDraw.Draw(im)
fontroot=Path(os.environ.get("NOTO_FONT_DIR","/usr/share/fonts/opentype/noto"))
def txt(x,y,s,size,fill='#F1F5F9',bold=False):
 f=fontroot/('NotoSansCJK-Bold.ttc' if bold else 'NotoSansCJK-Regular.ttc')
 d.text((x,y),s,font=ImageFont.truetype(str(f),size,index=3),fill=fill)
def rect(x,y,r,b,c,radius=20):d.rounded_rectangle((x,y,r,b),radius,fill=c)
teal='#77DDC4'; secondary='#BCDBE8'
rect(70,57,339,103,'#153242',23)
txt(88,62,'CASE STUDY / PILOT',23,teal,True)
txt(70,118,'CellGemma 如何驗證？',64,bold=True)
txt(73,206,'A549 × Panobinostat  |  3090 單筆推論 × 同盤實測',31,secondary)
for i,(title,sub) in enumerate([('01   CPU 鎖定','核對完整提示與 token IDs'),('02   GPU 推論','保留原始輸出及停止原因'),('03   CPU 評分','同一實測，比基準與模型')]):
 x=70+i*497
 rect(x,290,x+465,412,'#132737')
 txt(x+22,304,title,34,teal,True)
 txt(x+22,363,sub,27,secondary)
txt(72,470,'平均絕對誤差（MAE）',34,bold=True)
txt(1318,478,'越低越好',25,secondary)
paths=list(csv.DictReader((root/'results/observed-summary.csv').open()))
for i,(r,label,c) in enumerate(zip(paths,['只用平均反應','加上模型修正 A','加上模型修正 B'],['#65839C','#77DDC4','#62BAC6'])):
 y=543+82*i
 txt(73,y,label,30)
 rect(450,y+10,1280,y+41,'#203646',16)
 rect(450,y+10,450+int(float(r['mae'])/.05*830),y+41,c,16)
 txt(1318,y,r['mae'],31,c,True)
rect(70,815,1530,935,'#172633')
txt(93,830,'20 個處理細胞 + 20 個對照細胞，兩組各來自一個孔。',31,'#F7DFAC',True)
txt(93,885,'流程試跑，不是獨立驗證；A／B 是解析規則，不代表兩次獨立實驗。',27,secondary)
im.save(root/'assets/share-zh-TW.png',optimize=True)
