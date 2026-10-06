#New Day, New Chat. Who initiates?
import datetime as dt
currdate=0
firstchats={}
for i,t in enumerate(data['d&t']):
    if t.date()!=currdate:
        if data['user'][i] in firstchats:
            firstchats[data['user'][i]]+=1
        else:
            firstchats[data['user'][i]]=1
        currdate=t.date()
#Who ends?
lastchats={}
currdate=0
for i,t in list(enumerate(data['d&t']))[::-1]:
    if t.date()!=currdate:
        if data['user'][i] in lastchats:
            lastchats[data['user'][i]]+=1
        else:
            lastchats[data['user'][i]]=1
        currdate=t.date()