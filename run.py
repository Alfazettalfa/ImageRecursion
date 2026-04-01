import os
from main import Unit
from matplotlib import pyplot as plt
from PIL import Image
import cv2
import numpy as np
import cloudpickle
import pickle
from PIL import Image
import time
import pygame as pg
from pygame.locals import *


def prepareImages():
    #Unit.Images = [np.array(Image.open("Images//" + f)) for f in os.listdir("Images//")]
    Unit.Images = [np.array(Image.open("Images//" + f)) for f in os.listdir("Images//")]
    for i, im in enumerate(Unit.Images):
        im = cv2.resize(src=im, dsize=(Unit.lenght, Unit.lenght))
        if im.shape[-1] == 4:
            im = im[..., :3]
        Unit.Images[i] = im
        Unit.preparedImages.append(
            Unit(content=im, ImageID=i, end=True))
    Unit.preparedImages = np.array(Unit.preparedImages)
    Unit.Images = np.array(Unit.Images)

def getUnit(target=''):
    targetID = 0
    for i, f in enumerate(os.listdir("Images//")):
        if f == target:
            targetID = i
    level0 = []
    for i, im in enumerate(Unit.preparedImages):
        print(f"Level 0: {i / len(Unit.preparedImages)*100}%")
        new = Unit(ImageID=i)
        new.construct(children=Unit.preparedImages)
        level0.append(new)
    Unit.preparedImages1 = np.array(level0)
    level1 = []
    for i, im in enumerate(Unit.preparedImages):
        print(f"Level 1: {i / len(Unit.preparedImages)*100}%")
        new = Unit(ImageID=i)
        new.construct(children=level0)
        level1.append(new)
    return level1, targetID

def getFrame(U, targetSize, area=1.):
    maximum = Unit.lenght**3 - 1
    offset = maximum * (1 - area)/2
    maximum *= area

    def transformN(n):
        n = int(offset + n*maximum/targetSize)
        N = np.empty(shape=(3))
        for index in range(3, 0, -1):
            f = Unit.lenght**(index - 1)
            m = n//f
            N[3 - index] = m
            n -= m*f
        return N

    table = np.empty(shape=(targetSize, 3), dtype=np.uint8)
    for n in range(targetSize):
        table[n] = transformN(n)

    indizes = U.contentIndizes[np.array([table[:, 0]]).T, np.array([table[:, 0]])].T
    buffer1 = np.swapaxes(Unit.Images[indizes, np.array([table[:, 1]]), np.array([table[:, 1]]).T], 0, 1)
    buffer2 = U.preparedImages1[indizes]
    f = np.vectorize(pyfunc=lambda abc, c1, c2: abc.content[c1, c2].imageID)
    buffer2 = f(buffer2, np.array([table[:, 1]]).T, np.array([table[:, 1]]))
    buffer2 = Unit.Images[buffer2, np.array([table[:, 2]]).T, np.array([table[:, 2]])]
    return np.array(buffer1 * Unit.currentDepthDfloat1 + buffer2 * Unit.currentDepthDfloat, dtype=np.uint8)

def getVideo(Bilder = 10, bps=20, Zoom=.98, Auflösung=1000, Name='testvid',
             Target='Ripley.jpg', lenght=69):
    if not lenght%2: lenght += 1
    Unit.layers = int(3 - Bilder * np.log(Zoom) / np.log(lenght)) if Bilder != np.inf else np.inf
    print("layers: ", Unit.layers)
    Unit.lenght = lenght
    prepareImages()
    Unit.nodes, Unit.targetID = getUnit(target=Target)
    Starteinheit = Unit.nodes[Unit.targetID]
    aZoom = 1
    video = cv2.VideoWriter('Videos//' + Name + '.avi', 0, bps, (Auflösung, Auflösung))
    aa = bb = time.time()
    k = 0
    pg.init()
    display = pg.display.set_mode((Auflösung, Auflösung))
    cc = 0
    while k < Bilder or Bilder == np.inf:
        k += 1
        print(k, bb - aa, cc)
        aa = time.time()
        bild = getFrame(U=Starteinheit, targetSize=Auflösung, area=aZoom)
        bb = time.time()
        screenArray = pg.surfarray.make_surface(np.swapaxes(bild, 0, 1))
        display.blit(screenArray, (0, 0))
        pg.display.update()
        for event in pg.event.get():
            if event.type == pg.QUIT:
                assert False
        cc = time.time() - bb
        aZoom *= Zoom
        if 1/aZoom >= Unit.lenght:
            aZoom *= Unit.lenght
            index = Starteinheit.content[Unit.lenght//2, Unit.lenght//2].imageID
            Starteinheit = Unit.nodes[index]
        Unit.setDepthParameters(aZoom)
    video.release()





getVideo(Bilder=np.inf, bps=20, Zoom=0.99, Auflösung=900, lenght=35 , Name='Video5')
