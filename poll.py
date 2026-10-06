import re
#NOTE extract text for count.
#Gets Messages which are polls
polls=data.loc[data.type=="POLL"]
pollcount=len(polls)

votes=[]
numoptions=[]
commonwords={}
topoptionvotes=0
topoption=''
topoptionpoll=''

for p in polls.msg: 
    v=re.findall('\((\d+) votes?\)',p)
    for id, i in enumerate(v):
        if int(i)>topoptionvotes:
            topoptionvotes=int(i)
            topoption=p.splitlines()[id+1]
            topoptionpoll=p.splitlines()[0]
            

    #Counts total number of options and votes
    numoptions.append(len(v))
    votes.append(sum(map(int,v)))
    #counts frequency of words

    #filterout tags
    words=re.sub('\(\d+ votes?\)','',p.replace('OPTION:',''))
    words=words.lower().translate(str.maketrans(dict.fromkeys(punc))).split()
    for w in words:
        if w in commonwords:
            commonwords[w]+=1
        else:
            commonwords[w]==1
    commonwords=dict(sorted(commonwords.items,lambda x: x[1],True))

# TODO  Add one which finds the most voted poll, most voted option and count.
mostvotedcount=max(votes)
mostvotedpoll=polls.msg.to_list()[votes.index(max(votes))]
mostvotedpollopcount=max(re.findall('\((\d+) votes?\)',mostvotedpoll))
mostvotedpollop=polls.msg.to_list()[re.findall('\((\d+) votes?\)',mostvotedpoll).index(mostvotedpollopcount)]
#REfactor this. It can be better.

# graph votes num options commonwords