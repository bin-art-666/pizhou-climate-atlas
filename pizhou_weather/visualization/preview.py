"""Contact sheet for inspecting the complete set of generated figures."""
from PIL import Image, ImageOps, ImageDraw
from pizhou_weather import settings as c


def create_preview():
    paths = sorted((c.ROOT/'outputs/figures').glob('*.png'))
    width, height, columns = 550, 350, 3
    rows = (len(paths)+columns-1)//columns
    canvas = Image.new('RGB',(width*columns,height*rows),'white')
    draw = ImageDraw.Draw(canvas)
    for i,path in enumerate(paths):
        with Image.open(path) as source:
            thumb = ImageOps.contain(source.convert('RGB'),(width-12,height-28))
        x,y = (i%columns)*width,(i//columns)*height
        canvas.paste(thumb,(x+(width-thumb.width)//2,y))
        draw.text((x+10,y+height-20),path.name,fill='black')
    folder = c.ROOT/'outputs/previews'
    folder.mkdir(parents=True,exist_ok=True)
    canvas.save(folder/'figure_overview.png')
