from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import json,csv,math

def button(label,action,primary=False):
    b=QPushButton(label)
    b.setProperty('primary',primary)
    b.clicked.connect(lambda:action())
    return b

def line(*items):
    w=QWidget()
    l=QHBoxLayout(w)
    l.setContentsMargins(0,0,0,0)
    for x in items:
        if x is None:
            l.addStretch()
        else:
            l.addWidget(QLabel(x) if isinstance(x,str) else x)
    return w

def spin(low,high,value):
    w=QSpinBox()
    w.setRange(low,high)
    w.setValue(value)
    return w

def combo(labels,default=None):
    w=QComboBox()
    w.addItems(list(labels))
    if default is not None:
        w.setCurrentText(default)
    return w

class Grid(QTableWidget):
    def __init__(self):
        super().__init__()
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.verticalHeader().hide()
        self.horizontalHeader().setStretchLastSection(True)
        self.setWordWrap(False)
        self.rows=[]

    def fill(self,rows):
        self.rows=rows
        keys=list(dict.fromkeys(k for row in rows for k in row))
        self.setColumnCount(len(keys))
        self.setRowCount(len(rows))
        self.setHorizontalHeaderLabels([k.replace('_',' ') for k in keys])
        for i,row in enumerate(rows):
            for j,k in enumerate(keys):
                x=row.get(k,'')
                text=f'{x:.6g}' if isinstance(x,float) else str(x)
                item=QTableWidgetItem(text)
                item.setToolTip(text)
                self.setItem(i,j,item)
        self.resizeColumnsToContents()
        for j in range(len(keys)):
            self.setColumnWidth(j,min(500,self.columnWidth(j)+20))

    def pairs(self,d):
        self.fill([dict(Field=k,Value=v) for k,v in d.items()])

    def write(self,path):
        with open(path,'w',newline='',encoding='utf8') as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in self.rows for k in r)))
            w.writeheader()
            w.writerows(self.rows)

class Plot(FigureCanvasQTAgg):
    def __init__(self):
        super().__init__(Figure(figsize=(6,3),layout='constrained'))
        self.setMinimumSize(320,180)
        self.dark=False
        self.ax=self.figure.subplots()
        self.style(False)

    def style(self,dark):
        self.dark=dark
        bg,fg=('#192633','#e4ecf3') if dark else ('white','#243643')
        self.figure.set_facecolor(bg)
        ax=self.ax
        ax.set_facecolor(bg)
        ax.tick_params(colors=fg,labelsize=9)
        for x in [ax.title,ax.xaxis.label,ax.yaxis.label]:
            x.set_color(fg)
        for side,s in ax.spines.items():
            s.set_color(fg)
            s.set_visible(side in ('left','bottom'))
        ax.grid(axis='y',alpha=.17)
        self.draw_idle()

    def hist(self,data,key,view,bins):
        ax=self.ax
        ax.clear()
        if data:
            a,b=zip(*data)
            d=[math.remainder(y-x,math.tau) if key=='phi' else y-x for x,y in data]
            if view=='Overlay':
                ax.hist([a,b],bins,histtype='step',linewidth=2,color=['#14b8a6','#e69947'],label=['Original','Reconstructed'])
                ax.legend()
            else:
                v={'Difference':d,'Absolute error':list(map(abs,d)),
                   'Relative error':[abs(y/x) for x,y in zip(a,d) if x]}[view]
                if v:
                    ax.hist(v,bins,color='#139f92')
                else:
                    ax.set_title('No nonzero references')
            unit='' if view=='Relative error' or key in ('deltaR','eta') else ' (rad)' if key=='phi' else ' (GeV)'
            ax.set_xlabel(key+unit)
            ax.set_ylabel('Count')
        else:
            ax.set_title('Undefined or no observations')
        self.style(self.dark)
