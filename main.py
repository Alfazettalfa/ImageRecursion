import numpy as np
from collections import deque


class Unit:
    lenght = 80
    Images = []
    preparedImages = []
    currentDepth = 0
    currentDepthInt = 0
    currentDepthDfloat = 0
    currentDepthDfloat1 = 1
    layers = 3
    nodes = []
    targetID = 0

    @classmethod
    def setDepthParameters(cls, a):
        cls.currentDepth = -np.log(a) / np.log(Unit.lenght)
        cls.currentDepthInt = int(Unit.currentDepth)
        cls.currentDepthDfloat = (Unit.currentDepth - int(Unit.currentDepth))**2
        cls.currentDepthDfloat1 = 1 - Unit.currentDepthDfloat
    @classmethod
    def T(cls, a, b):
        return np.sqrt(sum((a-b)**2))

    def __init__(self, content = None, ImageID=None, end=False, value = None):
        self.end = end
        self.value = value
        self.imageID = ImageID
        self.content = content
        if end:
            self.value = np.array([int(np.sum(content[:, :, n])/Unit.lenght**2) for n in range(3)])
        else:
            self.value = np.zeros(shape=(3), dtype=np.int32)
            self.content = np.empty(shape=(Unit.lenght, Unit.lenght), dtype=object)
            self.contentIndizes = np.empty(shape=(Unit.lenght, Unit.lenght), dtype=np.int16)

    def getPixel(self, x, y):
        return Unit.preparedImages[self.imageID].content[x, y, :]

    def get(self, x, y):#, step=0, end=False):
        return Unit.currentDepthDfloat * \
            Unit.preparedImages[self.content[x[0], y[0]].contentIndizes[x[1], y[1]]].content[x[2], y[2], :]


    def construct(self, children):
        for x in range(Unit.lenght):
            for y in range(Unit.lenght):
                index = np.argmin([
                    Unit.T(Unit.preparedImages[self.imageID].content[x, y, :], children[n].value)
                    for n in range(len(children))])
                self.content[x, y] = children[index]
                self.contentIndizes[x, y] = index
        self.value = np.array([int(np.sum(Unit.preparedImages[self.imageID].content[:, :, n])/Unit.lenght**2) for n in range(3)])
