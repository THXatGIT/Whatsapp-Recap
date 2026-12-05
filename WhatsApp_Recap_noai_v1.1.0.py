# The recap is now even more oragnised with more features
# Added better filters
#Tapping the overall recap button now resets the settings without the need to press the save settings
# Added Year count graph
# Program will stop if nothing happens on that day
#bug5 if no messages are sent on a specific time range, error would be thrown
#bug6 Long words (resolved)
#font be wonk

#Added Summarizer
#add warnings
#add bump chart for frequency of words?
import os
import re
import sys
import threading
from string import punctuation as punc
punc='@{"\\】)？～_。》：:~=]%;—&、｝）,}(`\'￥->【|#^（.!*?+[/｛<…！《$；，'#includes chinese now hopefully all that's needed
import emoji as e
from random import randint
from pandas import DataFrame as df
from pandas import concat
from pandas import to_numeric as tonum
import numpy as np
import matplotlib
matplotlib.use('agg')#To deal with seg fault from running threads? #now I dont see any plots
import matplotlib.pyplot as plt 
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap as lsc
from matplotlib.offsetbox import OffsetImage,AnnotationBbox
import wordcloud as wc
from PIL import Image,ImageDraw,ImageFont,ImageTk
import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox
import ctypes
import datetime
import traceback
from WA2PD import to_pd
def errorcatcher(func):
    def wrapper():
        try:
            func()
        except:
            print(traceback.format_exc())
            messagebox.showerror("Request","Please inform me about the issue stated by the following error message")
            messagebox.showerror("Error!",traceback.format_exc())
    return wrapper
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
def fontwrap(font,text,paragraphs):
    wrappedtext=""
    line=""
    placeholder=""
    for i in text:
        if len(wrappedtext.splitlines())==paragraphs-1:
            placeholder="..." # For effect in the final line
        if len(wrappedtext.splitlines())>=paragraphs:
            break
        else:
            if font.getlength(line+i+placeholder)+e.emoji_count(line+i)*48<=719 and i != "\n":
                line+=i #Continue adding if there's still space
            elif i=="\n":
                wrappedtext+=line+"\n"
                line="" #start newline at newline. This also means no ... if it cuts off at \n
            else:
                wrappedtext+=line[:line.rfind(" ")]+placeholder+"\n" #Oh, this automatically backspaces the last line if there isn't a space
                if line.rfind(" ")==-1:
                    line=i
                else:
                    line=line[line.rfind(" ")+1:]+i
    if len(wrappedtext.splitlines())<paragraphs:
        wrappedtext+=line # To add the last line in in the case it does not extend beyond 3 para
    return wrappedtext
myappid = 'mycompany.myproduct.subproduct.version' # arbitrary string
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except AttributeError:
    pass
# init tk page
root=tk.Tk()
# get images
mascots=[ImageTk.PhotoImage(Image.open(resource_path(f"mascot/Whatsapp Recap Mascot{i}.png")).resize((90,78))) for i in range(1,6)]
root.wm_iconphoto(True, mascots[0])
root.title('WhatsApp Recap noai v1.3.0-beta1')
root.geometry('1920x1080')
table=None
txtfile=''
complete=''
bg=''
bg2=None
finalbg=None
group=''
names=[]
recapyear=tk.StringVar()
recapmonth=tk.StringVar()
recapday=tk.StringVar()
recaphour=tk.StringVar()
recapyear2=tk.StringVar()
recapmonth2=tk.StringVar()
recapday2=tk.StringVar()
recaphour2=tk.StringVar()
recapname=tk.StringVar()
# recapyear.set(str(datetime.date.today().year))
recapyear.set("All")
recapmonth.set("All")
recapday.set("All")
recaphour.set("All")
recapname.set('All')
listofyears=[i for i in range(2009,datetime.date.today().year+1)]
listofdays=[i for i in range(1,32)]
listofhour=['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23']
canvafont=resource_path("fonts/CanvaSans-Bold.otf")
kaiti=resource_path("fonts/STKaiti.ttf")
arial=resource_path("fonts/arial.ttf")
directory='C:/'

daterangeactive=False
recapyear2.set("All")
recapmonth2.set("All")
recapday2.set("All")
recaphour2.set("All")
complete=tk.Label(root,font=(canvafont,17),fg='#0fd012')
recaps=[recapyear,recapmonth,recapday,recaphour]
rangerecaps=[recapyear2,recapmonth2,recapday2,recaphour2]
filteredtextstring=''
recapbutton=''
filename=tk.Label(root,font=(canvafont,17),fg='#0fd012')
# Mass Recap
def massrecap():
    global txtfile,finalbg
    txtfilecopy=txtfile
    for i in txtfilecopy:
    #TODO Add progress bar
        txtfile=i
        recapfunc()
        finalbg.save(f"{group} Whatsapp Recap.png")
    # For efficiency, Preview and save buttons would be disabled, all images would be automatically saved
    txtfile=txtfilecopy
    complete.config(text=f'Separate Recap of {len(txtfile)} Files Complete!\n All have been automatically saved')
    complete.grid(row=5,column=0)
# #main code below
@errorcatcher
def recapfunc():
    global txtfile,complete,bg,bg2,finalbg,group,recapyear,recapmonth,recapday,recaphour,listofyears,listofhour,listofdays,table,filteredtextstring
    # To get fonts from fonts folder only so fonts won't be a problem across systems
    complete.config(text='Starting Recap...') # Threading done! Msg1
    complete.grid(row=5,column=0)
    plt.rcParams['font.family']="sans-serif"
    fm.fontManager.addfont(kaiti)
    fm.fontManager.addfont(arial)
    f1 = fm.FontProperties(fname=arial)
    f2=fm.FontProperties(fname=kaiti)
    print([f1.get_name(),f2.get_name()])
    plt.rcParams["font.sans-serif"]=[f2.get_name()]
    #---
    iosmode=False
    year=[]
    month=[]
    date=[]
    dateofweek=[]
    hr=[]
    min=[]
    user=[]
    message=[]
    group=re.findall('WhatsApp Chat with ((?:(?<!WhatsApp Chat with).)+)\.txt$',txtfile)[0]
    monthname={'01': 'January', '02': 'February', '03': 'March', '04': 'April', '05': 'May', '06': 'June', '07': 'July', '08': 'August', '09': 'September', '10': 'October', '11': 'November', '12': 'December'}
    timename=['12AM','1AM', '2AM', '3AM', '4AM', '5AM', '6AM', '7AM', '8AM', '9AM', '10AM', '11AM', '12PM', '1PM', '2PM', '3PM', '4PM', '5PM', '6PM', '7PM', '8PM', '9PM', '10PM', '11PM']
    datename=['Monday','Tuesday','Wednesday',"Thursday","Friday","Saturday","Sunday"]
    timedict={j:i for i,j in zip(listofhour,timename)}
    table,group,isgroup=to_pd(txtfile,group) #isgroup checks if it is DM or groupchat
    #input validation
    if not group: #The input val takes place in WA2PD
        complete.config(text=f"This file is invalid")
        complete.grid(row=5,column=0)
    # Prevents impossible dates from entering
    if recapmonth.get()!="All" and recapday.get()!="All":
        recapmonthnum=int(list(monthname.keys())[list(monthname.values()).index(recapmonth.get())]) # TO obtain the month number easily
        try:
            if recapyear.get()!= "All": #TODO make recap month into number instead of name to get rid of this monstrosity
                if datetime.datetime(int(recapyear.get()),recapmonthnum,int(recapday.get())) > datetime.datetime.now():
                    complete.config(text=f"The date does not exist... Yet") #Not going to bother about month or hour
                    complete.grid(row=5,column=0)
                    return
        except ValueError:
            complete.config(text=f"This date does not exist")
            complete.grid(row=5,column=0)
            return
        
    if recapmonth2.get()!="All" and recapday2.get()!="All":
        try:
            datetime.datetime(2024,int(list(monthname.keys())[list(monthname.values()).index(recapmonth2.get())]),int(recapday2.get()))
            if recapyear2.get()!= "All":
                if datetime.datetime(int(recapyear2.get()),int(list(monthname.keys())[list(monthname.values()).index(recapmonth2.get())]),int(recapday2.get()))>datetime.datetime.now():
                    complete.config(text=f"The date does not exist... Yet")
                    complete.grid(row=5,column=0)
                    return
        except ValueError:
            complete.config(text=f"This date does not exist")
            complete.grid(row=5,column=0)
            return
    #Age of Chat
    birth=table['d&t'].min()
    #Filter time!
    filteredtable=table.loc[~table['user'].str.contains("System")]#~ means invert
    systemtable= table.loc[table['user'].str.contains("System")] 
    #more complicated filter
    #note to self, prevent smaller dates at bottom and ensure catergories are filled
    if daterangeactive:
        #restrict incomplete date ranges
        if sum(1 for i in [recapyear.get(),recapyear2.get()] if i!='All')==1:
            complete.config(text=f"Fill up Both Year catergories")
            complete.grid(row=5,column=0)
            return
        if sum(1 for i in [recapmonth.get(),recapmonth2.get()] if i!='All')==1:
            complete.config(text=f"Fill up Both Month catergories")
            complete.grid(row=5,column=0)
            return
        if sum(1 for i in [recapday.get(),recapday2.get()] if i!='All')==1:
            complete.config(text=f"Fill up Both Day catergories")
            complete.grid(row=5,column=0)
            return
        if sum(1 for i in [recaphour.get(),recaphour2.get()] if i!='All')==1:
            complete.config(text=f"Fill up Both Hour catergories")
            complete.grid(row=5,column=0)
            return
        # Where the 'fun' part begins
        if any(i.get()=='All' for i in recaps+rangerecaps):
            if sum(1 for i in recaps if i.get()!='All')==1:
                if recapyear.get()!='All':
                    filteredtable=filteredtable.loc[(table['d&t'].dt.year>=int(recapyear.get()))&(table['d&t'].dt.year<=int(recapyear2.get()))]
                elif recapmonth.get()!='All':
                    filteredtable=filteredtable.loc[(table['d&t'].dt.month>=recapmonthnum)&(table['d&t'].dt.month<=int(list(monthname.keys())[list(monthname.values()).index(recapmonth2.get())]))]
                elif recapday.get()!="All":
                    filteredtable=filteredtable.loc[(table['d&t'].dt.day>=int(recapday.get()))&(table['d&t'].dt.day<=int(recapday2.get()))]
                elif recaphour.get()!='All':
                    filteredtable=filteredtable.loc[(table['d&t'].dt.hour>=int(timedict[recaphour.get()]))&(table['d&t'].dt.hour<=int(timedict[recaphour2.get()]))]
            elif sum(1 for i in recaps if i.get()!='All')==2:
                if recapyear.get()!='All':
                    if recapmonth.get()!='All':
                        filteredtable=filteredtable.loc[(table['d&t'].dt.floor('m')>=f"{recapyear.get()}-{recapmonth.get()}")&(table['d&t'].dt.floor('m')<=f"{recapyear2.get()}-{recapmonth2.get()}")]
                    elif recapday.get()!='All':
                        filteredtable=filteredtable.loc[(table['d&t'].dt.year>=int(recapyear.get()))&(table['d&t'].dt.year<=int(recapyear2.get()))]
                        filteredtable=filteredtable.loc[(table['d&t'].dt.day>=int(recapday.get()))&(table['d&t'].dt.day<=int(recapday2.get()))]
                    else:
                        filteredtable=filteredtable.loc[(table['d&t'].dt.year>=int(recapyear.get()))&(table['d&t'].dt.year<=int(recapyear2.get()))]
                        filteredtable=filteredtable.loc[(table['d&t'].dt.hour>=int(recaphour.get()))&(table['d&t'].dt.hour<=int(recaphour2.get()))]
                elif recapmonth.get()!='All':
                    if recapday.get()!='All':
                        dfmerge=[]
                        for y in listofyears:
                            dfmerge.append(filteredtable.loc[(table['d&t'].dt.floor('d')>=f"{y}-{recapmonth.get()}-{recapday.get()}")&(table['d&t'].dt.floor('d')<=f"{y}-{recapmonth2.get()}-{recapday2.get()}")])
                        filteredtable=concat(dfmerge)
                    else:
                        filteredtable=filteredtable.loc[(table['d&t'].dt.month>=recapmonthnum)&(table['d&t'].dt.month<=recapmonthnum)]
                        filteredtable=filteredtable.loc[(table['d&t'].dt.hour>=int(recaphour.get()))&(table['d&t'].dt.hour<=int(recaphour2.get()))]
                else:
                    filteredtable=filteredtable.loc[(table['d&t'].dt.day>=int(recapday.get()))&(table['d&t'].dt.day<=int(recapday2.get()))]
                    filteredtable=filteredtable.loc[(table['d&t'].dt.hour>=int(recaphour.get()))&(table['d&t'].dt.hour<=int(recaphour2.get()))]
            else:
                if recapyear.get()!='All':
                    if recapmonth.get()!='All':
                        if recapday.get()!='All':
                            filteredtable=filteredtable.loc[(table['d&t'].dt.floor('d')>=f"{recapyear.get()}-{recapmonth.get()}-{recapday.get()}")&(table['d&t'].dt.floor('d')<=f"{recapyear2.get()}-{recapmonth2.get()}-{recapday2.get()}")]
                        else:
                            filteredtable=filteredtable.loc[(table['d&t'].dt.floor('m')>=f"{recapyear.get()}-{recapmonth.get()}")&(table['d&t'].dt.floor('m')<=f"{recapyear2.get()}-{recapmonth2.get()}")]
                            filteredtable=filteredtable.loc[(table['d&t'].dt.hour>=int(timedict[recaphour.get()]))&(table['d&t'].dt.hour<=int(timedict[recaphour2.get()]))]
                    #else: 
                        #why, why do you want this?
                else:
                    dfmerge=[]
                    for y in listofyears:
                        dfmerge.append(filteredtable.loc[(table['d&t'].dt.floor('h')>=f"{y}-{recapmonth.get()}-{recapday.get()}-{recaphour.get()}")&(table['d&t'].dt.floor('h')<=f"{y}-{recapmonth2.get()}-{recapday2.get()}-{recaphour2.get()}")])
                    filteredtable=concat(dfmerge)
        else:
            filteredtable=filteredtable.loc[(table['d&t'].dt.floor('h')>=f"{recapyear.get()}-{recapmonth.get()}-{recapday.get()}-{recaphour.get()}")&(table['d&t'].dt.floor('h')<=f"{recapyear2.get()}-{recapmonth2.get()}-{recapday2.get()}-{recaphour2.get()}")]
    else:
        if recapyear.get()!="All":
            filteredtable=filteredtable.loc[table['d&t'].dt.year==int(recapyear.get())]
        if recapmonth.get()!="All":
            filteredtable=filteredtable.loc[table['d&t'].dt.month==recapmonthnum]
        if recapday.get()!="All":
            filteredtable=filteredtable.loc[table['d&t'].dt.day==int(recapday.get())]
        if recaphour.get()!="All":
            filteredtable=filteredtable.loc[table['d&t'].dt.hour==int(timedict[recaphour.get()])]
    # Copies to calc long term things like age 
    dateclone=filteredtable["d&t"]
    messageclone=filteredtable["msg"].to_list()
    userclone=filteredtable["user"]
    if recapname.get()!="All":
        #saved for comparison
        namerank=chainrank=filteredtable["user"].to_list()
        msglenrank=[len(i) for i in filteredtable["msg"].to_list()]
        emojirank=sum(len(e.emoji_list(i)) for i in filteredtable["msg"].to_list())
        mediarank=len(filteredtable.loc[filteredtable['type'].str.contains('MEDIA')])
        #URGH! This is NOT efficient
        filteredtable=filteredtable.loc[table["user"]==recapname.get()]
    user=filteredtable["user"].to_list()
    year=filteredtable['d&t'].dt.strftime("%Y").to_list()
    month=filteredtable['d&t'].dt.strftime("%m").to_list()
    date=filteredtable['d&t'].dt.strftime("%d").to_list() #Redundancy?
    dateofweek=filteredtable['d&t'].dt.day_name().to_list()
    dayofweeknum=filteredtable['d&t'].dt.day_of_week.to_list()
    hr=filteredtable['d&t'].dt.strftime("%H").to_list()
    min=filteredtable['d&t'].dt.strftime("%M").to_list()
    message=filteredtable["msg"].to_list()
    daytime=filteredtable['d&t'].dt.date.to_list()
    if filteredtable.empty:
        complete.config(text=f"There's Nothing to recap here.")
        complete.grid(row=5,column=0)
        return
    filteredtextstring="".join(f"{u}:{m}\n" for u, m in zip(user,message))# Redundant?

    msglen=[len(i) for i in message]
    complete.config(text='Creating graphs...') # Threading done! Msg2
    #Longest messages
    longmsg=sorted(list(set(message)),key=len,reverse=True)[0:5]
    tuples=[(date[message.index(i)],monthname[month[message.index(i)]],year[message.index(i)],user[message.index(i)],hr[message.index(i)],min[message.index(i)],len(i)) for i in longmsg]
    toplen={i:j for i,j in zip(longmsg,tuples)}
    def piebar(title, piedata,bardatax,bardatay,xlabel,ylabel):
        global group
        plt.rcParams.update({'font.size': 15})
        plt.rc('axes',labelsize=30)
        fig,(pie,bar)=plt.subplots(1,2,figsize=(20,10))
        fig.suptitle(group+' '+title,fontsize=40)
        pie.pie(piedata, autopct='%1.1f%%',pctdistance=1.1,startangle=90,counterclock=False)
        # pie.legend(labels=dic.keys(),loc='lower left',bbox_to_anchor=(-0.2,0))
        bar.barh(list(bardatax)[::-1],list(bardatay)[::-1],color=(15/255,208/255,17/255))
        for index, value in enumerate(list(bardatay)[::-1]):
            bar.text(value, index, str(value),va='center')
        bar.set_xlabel(xlabel)
        bar.set_ylabel(ylabel)
        fig.canvas.draw()
        plt.close()
        return Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    # User Chat count
    if recapname.get()!="All":
        chatsperuser=piebar('Chats of user (%)',[len(user),len(namerank)-len(user)],[recapname.get(),"Others"],[len(user),len(namerank)-len(user)],'Total Chats','User')
    else:
        chatdic={}
        for i in user:
            if i in chatdic:
                chatdic[i]+=1
            else:
                chatdic[i]=1
        chatdic=dict(sorted(chatdic.items(), key=lambda item: item[1],reverse=True))
        chatsperuser=piebar('Chats per user',chatdic.values(),chatdic.keys(),chatdic.values(),'Total Chats','User')

    # Length stuff
    plt.clf()
    if recapname.get()!="All":
        locchatsperuser=piebar('Length of Chats user (%)',[sum(msglen),sum(msglenrank)-sum(msglen)],[recapname.get(),"Others"],[sum(msglen),sum(msglenrank)-sum(msglen)],'Total Length of Chats','User')
    else:
        lendic={}
        for id, person in enumerate(user):
            if person in lendic:
                lendic[person]+=msglen[id]
            else:
                lendic[person]=msglen[id]
        lendic=dict(sorted(lendic.items(), key=lambda item: item[1],reverse=True))
        locchatsperuser=piebar('Length of Chats per user',lendic.values(),lendic.keys(),lendic.values(),'Total Length of Chats','User')
    # chain stuff
    chaindict={}
    currname=user[0]
    currchainlen=0
    maxchainlen=0
    chainend=0
    if recapname.get() == "All":
        chainuser=user
    else:
        chainuser=chainrank
    for c,i in enumerate(chainuser):
        if i==currname:
            currchainlen+=1
        else:
            if currchainlen>maxchainlen:
                maxchainlen=currchainlen 
                chainend=c #the index of the next message after the longest chain
            if currname in chaindict:
                if chaindict[currname]<currchainlen:
                    chaindict[currname]=currchainlen 
                    if recapname.get()==currname:
                        userchaininfo=chainend-1 #saved for later
                        
            else:
                chaindict[currname]=currchainlen
                userchaininfo=chainend-1 #saved for later
                
            currname=i
            currchainlen=1
    # I'll add the streak stuf here
    longeststreaks={}
    for u in set(user):
        maxstreak=1
        currstreak=1
        streakrange=[]
        userdates=filteredtable.loc[filteredtable['user']==u]['d&t'].to_list()
        currstartdate=userdates[0]
        currenddate=userdates[0]
        for i,d in enumerate(userdates[:-1]):
            if (userdates[i+1].date()-d.date()).days==1:
                currstreak+=1
                currenddate=userdates[i+1]
            elif (userdates[i+1].date()-d.date()).days>1:
                 # This makes it such that if there are two long streaks, the earlier one would be it
                streakrange=[currstartdate,currenddate] if currstreak>maxstreak else streakrange
                maxstreak=currstreak if currstreak>maxstreak else maxstreak 
                currstreak=1
                currstartdate=userdates[i+1]
                currenddate=userdates[i+1]
        streakrange=[currstartdate,currenddate] if currstreak>=maxstreak else streakrange
        maxstreak=currstreak if currstreak>maxstreak else maxstreak
        longeststreaks[u]={'maxstreak':maxstreak,"streakrange":streakrange}
    longeststreaks=dict(sorted(longeststreaks.items(), key=lambda item: item[1]["maxstreak"],reverse=True))
    # print(longeststreaks)
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(longeststreaks.keys()),[i['maxstreak'] for i in list(longeststreaks.values())],color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Longest Streak (Days)')
    ax.set_ylabel('User')
    ax.set_title('Longest streak per user',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    streakgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()


            
    # finally
    if currchainlen>maxchainlen:
        maxchainlen=currchainlen 
        chainend=c
    if currname in chaindict:
        if chaindict[currname]<currchainlen:
                chaindict[currname]=currchainlen
                userchaininfo=chainend-1 #saved for later
    else:
        chaindict[currname]=currchainlen
        userchaininfo=chainend-1 #saved for later
    chaindict=dict(sorted(chaindict.items(), key=lambda item: item[1],reverse=True))
    #chain graph
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(chaindict.keys()),list(chaindict.values()),color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Longest uninterrupted chain length')
    ax.set_ylabel('User')
    ax.set_title('Longest uninterrupted chain per user',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    chaingraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()
    #links counter
    linklist=re.findall(r"(?:(?:https?):\/\/(?:www\.)?)?[a-zA-Z0-9@-]{2,256}\.[a-z]{2,6}\b[-a-zA-Z0-9@:%_\+.~#?&//=]*",' '.join(message)) # for all intents and purposes, this would work :sad:
    #still have to filter because regex is not complete.
    linklist=list(filter(lambda x: '@' not in x,linklist))
    # Filter out invalid top level domains for accuracy
    with open(resource_path('tlds-alpha-by-domain.txt'), 'r') as f:
        tld=f.read().splitlines()

    #TODO Count total number of links too. Wonder why I forgot that
    #Remember to convert to set later to count uniques links, unique subdomains,unique domains
    validlinklist=[]
    subdomaindict={}
    for i in linklist:
        subdomain=re.search(r"[\w|\d]+\.?[\w|\d]+\.[\w|\d]+",i.lower())
        if subdomain:
            # Filter out invalid top level domains for accuracy
            if subdomain.group()[subdomain.group().rfind('.')+1:].upper() in tld:
                validlinklist.append(i)
                if subdomain.group() in subdomaindict:
                    subdomaindict[subdomain.group()]+=1
                else:
                    subdomaindict[subdomain.group()]=1
    linklist=validlinklist
    domaindict={}
    for i in subdomaindict.keys():
        domain=re.search(r"(?:[\w|\d]+\.)?([\w|\d]+\.[\w|\d]+)",i)
        if domain:
            if domain.group(1) in domaindict: # the one is for the second capture group
                domaindict[domain.group(1)]+=subdomaindict[i]
            else:
                domaindict[domain.group(1)]=subdomaindict[i]
    domaindict=dict(sorted(domaindict.items(), key=lambda x: x[1],reverse=True))
    #Domain graph
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(domaindict.keys())[:10],list(domaindict.values())[:10],color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Domain Frequency')
    ax.set_ylabel('Domain')
    ax.set_title('Frequently linked Domains 🌐',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    urlgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()

    def bargraph(xdata,ydata,title,xlabel,ylabel,width=10,barlabel=True):
        plt.rc('axes',labelsize=15)
        fig,ax=plt.subplots(figsize=(width,5))
        # for index, value in enumerate(ydata):
        #     plt.text(index,value+1,str(value),ha='center')
        ax.bar(xdata,ydata,color=(15/255,208/255,17/255))
        if barlabel:
            ax.bar_label(ax.containers[0], label_type='edge')
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontsize=30)
        fig.canvas.draw()
        plt.close()
        return Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    # Messages per time (hr)
    lst=[]
    for i in listofhour:
        lst.append(hr.count(i))
    hfh=timename[lst.index(max(lst))]
    messagepertime=bargraph(listofhour,lst,"Total messages per time (hr)",'Time of message (hr)',"Messages")

    #Messages per day
    lst.clear()
    listofday=sorted(list(set(daytime)))
    for i in listofday:
        lst.append(daytime.count(i))
    hfday=listofday[lst.index(max(lst))]
    messageperday=bargraph(listofday,lst,"Total messages per day",'Day',"Messages",20,False)

    #Heatmap of messages at hour, day of week
    WRcolour=lsc.from_list('WRcolour',[(1,1,1),(15/255,208/255,17/255)])
    datehrmatrix=np.zeros((7,24))
    for x,y in zip(dayofweeknum,hr):
        datehrmatrix[int(x),int(y)]+=1
    fig,ax=plt.subplots(figsize=(10,5))
    ax.imshow(datehrmatrix,cmap=WRcolour)
    ax.set_yticks(range(7),labels=datename)
    for x in range(0,7):
        for y in range(0,24):
            text = ax.text(y, x, int(datehrmatrix[x, y]),ha="center", va="center",fontsize=12)
    plt.title("Heatmap of chats on each day of week and hour")
    plt.xlabel("Hour")
    plt.ylabel("Day of Week")
    fig.canvas.draw()
    datehrgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))

    #messages per month
    lst.clear()
    for i in monthname.keys():
        lst.append(month.count(i))
    hfm=list(monthname.values())[lst.index(max(lst))]
    messagepermonth=bargraph(monthname.keys(),lst,"Messages per month",'Month',"Messages")

    #messages per year
    lst.clear()
    deets=sorted(list(set(year)))
    for i in deets:
        lst.append(year.count(i))
    hfy=deets[lst.index(max(lst))]
    messageperyear=bargraph(deets,lst,"Messages per year",'Year',"Messages")

    # I need better organisation skill 
    lst.clear()
    for i in datename:
        lst.append(dateofweek.count(i))
    hfd=datename[lst.index(max(lst))]
    messageperdow=bargraph(datename,lst,"Messages per Day of Week",'Day of Week',"Messages")
    plt.rc('axes',labelsize=30) # reset to big

    #wordcloud
    wordlist=[]
    wordfreq={}
    for i in message:
        for j in i.lower().translate(str.maketrans(dict.fromkeys(punc))).split():
            wordlist.append(j) #removes punctuations
    emojidata=set(e.EMOJI_DATA)
    for i in wordlist:
        if i in wordfreq : 
            wordfreq[i]+=1
        else:
            if i not in wc.STOPWORDS and not any(k in emojidata for k in i ) and not i.isnumeric():#oops, might take longer now
                wordfreq[i]=1
    wordfreq=dict(sorted(wordfreq.items(), key=lambda item: item[1],reverse=True)[:10])
    #can deal with two different languages (Chinese and English Only) but FoNt bE WoNk
    wordcloud=wc.WordCloud(font_path=kaiti,width=800, height=400,background_color='white',max_words=100,color_func=lambda *args, **kwargs: (15,208,17)).generate((" ").join(message))
    plt.clf()
    fig,(wcld,bar)=plt.subplots(1,2,figsize=(20,10))
    fig.suptitle(group+' WordCloud',fontsize=60)
    wcld.imshow(wordcloud)
    wcld.axis("off")
    bar.barh(list(wordfreq.keys())[::-1],list(wordfreq.values())[::-1],color=(15/255,208/255,17/255))
    for index, value in enumerate(list(wordfreq.values())[::-1]):
        bar.text(value, index, str(value),va='center')
    bar.set_xlabel('Word frequency')
    bar.set_ylabel('Word')
    fig.canvas.draw()
    wc1=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))

    # Starting words
    startingwords={}
    for i in message:
        try:
            firstword=i.split()[0].lower()
            if firstword in startingwords:
                startingwords[firstword]+=1
            else:
                startingwords[firstword]=1
        except:
            pass
    startingwords=dict(sorted(startingwords.items(),key=lambda x: x[1],reverse=True))
    wordcloud2=wc.WordCloud(font_path=kaiti,width=800, height=400,background_color='white',max_words=100,color_func=lambda *args, **kwargs: (15,208,17)).generate_from_frequencies(startingwords)
    startingwords=dict(list(startingwords.items())[:10])
    plt.clf()
    fig,(wcld,bar)=plt.subplots(1,2,figsize=(20,10))
    fig.suptitle(group+' WordCloud of starting words',fontsize=60)
    wcld.imshow(wordcloud2)
    wcld.axis("off")
    bar.barh(list(startingwords.keys())[::-1],list(startingwords.values())[::-1],color=(15/255,208/255,17/255))
    for index, value in enumerate(list(startingwords.values())[::-1]):
        bar.text(value, index, str(value),va='center')
    bar.set_xlabel('Word frequency')
    bar.set_ylabel('Word')
    fig.canvas.draw()
    wc2=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    # Time to put the media category to good use
    media=filteredtable.loc[filteredtable['type'].str.contains('MEDIA')]
    mediacount=len(media)
    mediausers={u:media['user'].to_list().count(u) for u in set(media['user'].to_list())}
    mediausers=dict(sorted(mediausers.items(),key= lambda item:item[1],reverse=True))
    if recapname.get()!="All":
        mediaperuser=piebar("Media sent from user (%)",[mediacount,mediarank-mediacount],[recapname.get(),"Others"],[mediacount,mediarank-mediacount],'Total Media','User')
    else:
        mediaperuser=piebar("Media sent per person",list(mediausers.values()),list(mediausers.keys()),list(mediausers.values()),"Total Media","User")
    #emojitime!
    emodict={}
    emopeopledict={}# iwant it to be {name:{'count':int, emojis:{emoji:count,emoji:count ...}}
    emojicount=0
    for idx, m in enumerate(message):
        elist=e.emoji_list(m) #previous counter was erronous
        for i in elist:
            emojicount+=1
            if i['emoji'] in emodict:
                emodict[i['emoji']]+=1
            else:
                emodict[i['emoji']]=1
            if user[idx] in emopeopledict:
                emopeopledict[user[idx]]["count"]+=1
            else:
                emopeopledict[user[idx]]={'count':1,'emojis':{}}
            if i['emoji'] in emopeopledict[user[idx]]['emojis']:
                emopeopledict[user[idx]]["emojis"][i['emoji']]+=1
            else:
                emopeopledict[user[idx]]["emojis"][i['emoji']]=1
    emopeopledict=dict(sorted(emopeopledict.items(),key= lambda item:item[1]['count'],reverse=True))
    if recapname.get()!="All":
        emoperuser=piebar("Emojis of user (%)",[emojicount,emojirank-emojicount],[recapname.get(),"Others"],[emojicount,emojirank-emojicount],'Total Emojis','User')
    else:
        emoperuser=piebar(f"Emojis per person", [i['count'] for i in emopeopledict.values()],list(emopeopledict.keys()),[i['count'] for i in emopeopledict.values()],"Total Emojis","User")
    emodict=dict(sorted(emodict.items(), key=lambda item: item[1],reverse=True))
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(emodict.keys())[:10],list(emodict.values())[:10],color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Emoji Frequency')
    ax.set_ylabel('Emoji')
    ax.set_title('Frequently used emojis',fontsize=60)
    ax.invert_yaxis()
    for i,j in enumerate(list(emodict.keys())[:10]):
        eimg=Image.new("RGBA",(56,56))
        esurf=ImageDraw.Draw(eimg)
        esurf.text((0,0),j,font=ImageFont.truetype(resource_path('fonts/apple48.ttf'),48),embedded_color=True)
        im = OffsetImage(eimg, zoom=0.5)
        im.image.axes = ax
        ab = AnnotationBbox(im, (0,i), frameon=False, pad=0)
        ax.add_artist(ab)
    plt.tight_layout()
    fig.canvas.draw()
    emograph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()
    
    #Who starts
    currdate=0
    firstchats={}
    for i,t in dateclone.to_dict().items():
        if t.date()!=currdate:
            if userclone[i] in firstchats:
                firstchats[userclone[i]]+=1
            else:
                firstchats[userclone[i]]=1
            currdate=t.date()
    firstchats=dict(sorted(firstchats.items(),key=lambda x: x[1],reverse=True))
    #Who ends?
    lastchats={}
    currdate=0
    for i,t in list(dateclone.to_dict().items())[::-1]:
        if t.date()!=currdate:
            if userclone[i] in lastchats:
                lastchats[userclone[i]]+=1
            else:
                lastchats[userclone[i]]=1
            currdate=t.date()
    lastchats=dict(sorted(lastchats.items(),key=lambda x: x[1],reverse=True))
    #Graph for first
    if recapname.get()!='All':
        firstchats={recapname.get():firstchats[recapname.get()],"Others":sum(firstchats.values())-firstchats[recapname.get()]}
        lastchats={recapname.get():lastchats[recapname.get()],"Others":sum(firstchats.values())-lastchats[recapname.get()]}
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(firstchats.keys()),list(firstchats.values()),color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Chat Starter')
    ax.set_ylabel('User')
    ax.set_title('Chat Starters',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    firstgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()
    #graph for last
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(lastchats.keys()),list(lastchats.values()),color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Chat Ender')
    ax.set_ylabel('User')
    ax.set_title('Chat Enders',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    lastgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()

    #Edits to messages
    editspeople=filteredtable.loc[filteredtable.msg.str.contains('<This message was edited>')]['user'].value_counts().to_dict() # this is pretty efficient actually
    editspeople=dict(sorted(editspeople.items(),key=lambda x: x[1],reverse=True))
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(editspeople.keys()),list(editspeople.values()),color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Edits count')
    ax.set_ylabel('User')
    ax.set_title('Edited messages per user',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    editsgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()

    complete.config(text='Compiling graphs...') # Threading done! Msg3
    #PIL stuff
    recapimg=Image.new("RGB",(1588*2,2245*4))
    bg=Image.open(resource_path("background.png")).resize((1588,2245))
    Image.Image.paste(recapimg,bg)
    Image.Image.paste(recapimg,bg,(0,2245))
    Image.Image.paste(recapimg,bg,(1588,0))
    Image.Image.paste(recapimg,bg,(1588,2245))
    Image.Image.paste(recapimg,bg,(0,2245*2)) 
    Image.Image.paste(recapimg,bg,(1588,2245*2)) 
    Image.Image.paste(recapimg,bg,(0,2245*3)) 
    Image.Image.paste(recapimg,bg,(1588,2245*3)) 

    # recapimg=Image.new("RGB",(1588*2,2245*2))
    # Image.Image.paste(recapimg,bg)
    # Image.Image.paste(recapimg,bg,(1588,0))
    # Image.Image.paste(recapimg,bg,(0,2245))
    rcap=ImageDraw.Draw(recapimg)
    # rcap=ImageDraw.Draw(recapimg)
    def drawtext (pos,text,size,align="left",surface=rcap):
        global bg
        bfont=ImageFont.truetype(canvafont,150)
        sfont=ImageFont.truetype(canvafont,50)
        cfont=ImageFont.truetype(kaiti,50)
        msgfont=ImageFont.truetype(arial,30)
        cmsgfont=ImageFont.truetype(resource_path('fonts/msyh.ttc'),30) #Looks better when it's not light    
        timefont=ImageFont.truetype(arial,20)
        ctimefont=ImageFont.truetype(kaiti,20)
        efont=ImageFont.truetype(resource_path('fonts/apple48.ttf'),48)
        w,h=pos
        oriw=w
        if size=='big':
            _,_,w1,_=surface.textbbox((0,0),text,font=bfont,align=align)
            surface.text(((1588-w1)/2+w,h), text, fill=(15,208,17), font=bfont,stroke_width=10, stroke_fill='white',align=align)
        elif size=='small':# and text.isascii():
            h1=h
            _,_,offset,_=surface.textbbox((0,0),text,font=sfont,align=align)
            for i in e.analyze(text, non_emoji=True):
                i=i.chars
                if i=='\n':
                    w=oriw
                    h=h1
                elif i.isascii():
                    font = sfont
                elif i in e.EMOJI_DATA:
                    font = efont
                    _,_,w1,h1=surface.textbbox((w,h),i,font=font)
                    surface.text(((1588-offset)/2+w, h), i, font=font, fill=(15,208,17),embedded_color=True)
                    w=w1
                    continue
                else:
                    font = cfont
                _,_,w1,h1=surface.textbbox((w,h),i,font=font)
                surface.text(((1588-offset)/2+w, h), i, font=font, fill=(15,208,17), stroke_width=3, stroke_fill='white',embedded_color=True)
                w=w1
            # _,_,w1,_=surface.textbbox((0,0),text,font=sfont,align=align)
            # surface.text(((1588-w1)/2+w,h), text, fill=(15,208,17), font=sfont,stroke_width=3, stroke_fill='white',align=align)
        elif size=='msg':
            h1=h
            for i in e.analyze(fontwrap(cmsgfont,text,3), non_emoji=True): #I'll just ignore the overflow... It's probably good enough
                i=i.chars
                if i=='\n':
                    w=oriw
                    h=h1+12
                elif i.isascii():
                    font = msgfont
                elif i in e.EMOJI_DATA:
                    font = efont
                    _,_,w1,_=surface.textbbox((w,h),i,font=font)
                    surface.text((w, h-18), i, font=font ,fill='black',embedded_color=True)
                    w=w1
                    continue
                else:
                    font = cmsgfont
                _,_,w1,h1=surface.textbbox((w,h),i,font=font)
                surface.text((w, h), i, font=font ,fill='black',embedded_color=True)
                w=w1
            # if text.isascii():
            #     surface.text((w,h), fontwrap(msgfont,text,3),fill='black', font=msgfont,align=align)
            # else:
            #     surface.text((w,h), fontwrap(cmsgfont,text,3),fill='black', font=cmsgfont,align=align)
        elif size=='time':
            surface.text((w,h), text,fill='grey', font=timefont,align=align)
        elif size=='name':
            colours=["red","lawngreen","green","cyan","blue","purple","brown"]
            if text.isascii():
                surface.text((w,h), text,fill=colours[randint(0,6)], font=timefont,align=align)
            else:
                surface.text((w,h), text,fill=colours[randint(0,6)], font=ctimefont,align=align)
        else:
            _,_,w1,_=surface.textbbox((0,0),text,font=sfont,align=align)
            surface.text(((1588-w1)/2+w,h), text, fill=(15,208,17), font=cfont,stroke_width=3, stroke_fill='white',align=align)
    def drawline(ypos,surface=rcap):
        surface.line((0,ypos,1588*2,ypos),width=4,fill=(15,208,17))
    drawtext((1588/2,0),"Whatsapp Recap",'big')
    if recapname.get() != 'All':
        drawtext((0,200),f"{recapname.get()} in {group} has a total of",'small')
    else:
        drawtext((0,200),f"{group} has a total of",'small')
    drawtext((1588,200),"and",'small')
    drawtext((0,250),f"{len(message)}",'big')
    drawtext((1588,250),f"{emojicount}",'big')
    drawtext((1588,2580),f"{mediacount}",'big')
    drawtext((1588,425),"emojis used!",'small')
    drawtext((1588,2805),"medias sent!",'small')
    if recapfilter.get()==1:
        drawtext((0,425),"overall conversations!",'small')
    elif recapfilter.get()==2:
        if prevfilter.get()!="Day":
            drawtext((0,425),f"conversations last {prevfilter.get().lower()}!",'small')
        else:
            drawtext((0,425),f"conversations yesterday!",'small')
    elif recapfilter.get()==3 and not daterangeactive:
        discardtext=""
        preposition=""
        if recapyear.get()!="All":
            discardtext=recapyear.get()
            preposition="in"
        if recapmonth.get()!="All":
            discardtext= recapmonth.get()+" "+discardtext
            preposition="in"
        if recapday.get()!="All":
            discardtext=recapday.get()+" "+discardtext
            preposition="on"
        if recaphour.get()!="All":
            discardtext="at "+recaphour.get()+" "+discardtext
        drawtext((0,425),f"conversations {preposition} {discardtext}!",'small')
    elif daterangeactive:
        firstdate=''
        secondate=''
        if recapyear.get()!="All":
            firstdate=recapyear.get()
            secondate=recapyear2.get()
        if recapmonth.get()!="All":
            firstdate=f"{recapmonth.get()} {firstdate}"
            secondate=f"{recapmonth2.get()} {secondate}"
        if recapday.get()!="All":
            firstdate=f"{recapday.get()} {firstdate}"
            secondate=f"{recapday2.get()} {secondate}"
        if recaphour.get()!="All":
            firstdate=f"{recaphour.get()} {firstdate}"
            secondate=f"{recaphour2.get()} {secondate}"
        drawtext((0,425),f"conversations from {firstdate} to {secondate}!",'small')
    drawline(497)
    if recapname.get()!="All":
        if len(user)/len(namerank) < 0.5:
            drawtext((600,500),f"{recapname.get()}\nsent {len(user)*100/len(namerank):.1f}% \nof the messages",'small',"center")
        else:
            drawtext((600,500),f"{recapname.get()}\nsent {len(user)*100/len(namerank):.1f}% \nof \nTHE \nMESSAGES",'small',"center")
        if sum(msglen)/sum(msglenrank) < 0.5:
            drawtext((600,1105),f"{recapname.get()}\nhad {sum(msglen)*100/sum(msglenrank):.1f}% \nof the talk ",'small',"center")
        else:
            drawtext((600,1105),f"{recapname.get()}\nhad {sum(msglen)*100/sum(msglenrank):.1f}% \nof THE TALK ",'small',"center")
        drawtext((2188,500),f"{recapname.get()} \nSpammed \n{emojicount*100/emojirank:.1f}% of \nthe emojis",'small',"center")
        drawtext((2188,2880),f"{list(mediausers.keys())[0]} \nDelivered \n{mediacount*100/mediarank:.1f}% of \nthe media",'small',"center")
        drawtext((1588,1150),f"The LONGEST DAILY STREAK {recapname.get()} had was...",'small',"center" )
        drawtext((1588,1225),f"{list(longeststreaks.values())[0]['maxstreak']}","big","center")
        drawtext((1588,1400),"days!", "small","center")
        drawtext((1588,1450),f"From:\n{list(longeststreaks.values())[0]['streakrange'][0].strftime('%Y-%m-%d %H:%M')} to {list(longeststreaks.values())[0]['streakrange'][1].strftime('%Y-%m-%d %H:%M')}",'small',"center")
    else:
        drawtext((600,500),f"{list(chatdic)[0]} \nSent most of \nthe messages",'small',"center")
        try:
            drawtext((2188,500),f"{list(emopeopledict.keys())[0]} \nSpammed \nMOST of \nthe emojis",'small',"center")
        except IndexError:
            drawtext((2188,500),f"Zilch, None,\nNIL, NULL,\n0 emojis.",'small',"center")
        recapimg.paste(streakgraph.resize((1100,550)),(1588,1100))
        drawtext((2138,1100),f"{list(longeststreaks.keys())[0]}",'small',"center")
        drawtext((2138,1150),f"HELD the",'small',"center") #Thanks past me! I can just ignore the problem now :D
        drawtext((2138,1200),f"LONGEST",'small',"center")
        drawtext((2138,1250),f"DAILY",'small',"center")
        drawtext((2138,1300),f"STREAK",'small',"center")
        drawtext((2138,1350),f"From:",'small',"center")
        drawtext((2138,1400),f"{list(longeststreaks.values())[0]['streakrange'][0].strftime('%Y-%m-%d %H:%M')}",'small',"center")
        drawtext((2138,1450),f"to",'small',"center")
        drawtext((2138,1500),f"{list(longeststreaks.values())[0]['streakrange'][1].strftime('%Y-%m-%d %H:%M')}",'small',"center")
        try:
            drawtext((2188,2880),f"{list(mediausers.keys())[0]} \nDelivered \nMOST of \nthe media",'small',"center")
        except:
            drawtext((2188,2880),f"0TB, 0GB,\n0MB, 0KB, 0B\nof media",'small',"center")
        drawtext((600,1105),f"{list(lendic)[0]} \n Had the MOST \nto talk about",'small',"center")
    drawtext((1588,3500),f"This chat is now",'small',"center")
    age=(datetime.datetime.now()-birth).days
    drawtext((1588,3550),f"{age}",'big',"center")
    drawtext((1588,3750),f"days old!",'small',"center")
    drawtext((1588,3800),f"That's about {age//7} weeks or {round(age*12/365)} months or {age//365} years",'small',"center")
    #TODO compare to human
    interval=datetime.timedelta(0)
    startlong=0
    endlong=0
    dateandtimelist=dateclone.to_list()
    for i in range(len(dateandtimelist)-1):
        if interval<dateandtimelist[i+1]-dateandtimelist[i]:
            interval=dateandtimelist[i+1]-dateandtimelist[i]
            startlong=dateandtimelist[i]
            endlong=dateandtimelist[i+1]
    drawtext((1588,3900),f"Well, it was dead for up to {interval.days} days...",'small',"center")
    drawtext((1588,3950),f"From: {startlong} to {endlong}",'small',"center")
    drawtext((1588,4000),f"So... does it really count?",'small',"center")
    recapimg.paste(chatsperuser.resize((1200,600)),(0,500))
    recapimg.paste(locchatsperuser.resize((1200,600)),(0,1100))
    recapimg.paste(emoperuser.resize((1200,600)),(1588,500))
    recapimg.paste(mediaperuser.resize((1200,600)),(1588,2880))
    drawtext((0,1710),"Here are the TOP 5 LONGEST messages",'small','center')
    for msg,data in zip(toplen.keys(),toplen.values()):
        num=list(toplen.keys()).index(msg)
        d,m,y,n,h,mins,l=data
        rcap.rounded_rectangle((50,1790+160*num,1588/2,1940+160*num),fill=(217,253,211),radius=10)
        if msg.isascii():
            drawtext((75,1810+160*num),msg,'msg')
        else:
            drawtext((75,1810+160*num),msg,'msg')
        drawtext((1588/4,1810+165*num),f'{d} {m[:3]} {y}, {l} characters','small','center')
        drawtext((75,1790+160*num),f"~{n}",'name','center')
        drawtext((1588/2-55,1915+160*num),f'{h}:{mins}','time','center')
    drawline(2585) 
    # URL count 
    drawtext((1588,1710),f"There was a total of {len(set(linklist))} unique links sent",'small','center')
    drawtext((1588, 1810),f"Of which were {len(subdomaindict.keys())} unique subdomains",'small','center')
    drawtext((1588, 1910),f"and {len(domaindict.keys())} unique domains",'small','center')
    recapimg.paste(urlgraph.resize((1000,500)),(1882,2010))
    #section1
    drawtext((0,2580),"Some of you would have most likely been caught chatting...",'small')
    drawtext((-400,2655),f"in {hfy}",'small')
    drawtext((400,2655),f"in {hfm}",'small')
    drawtext((-400,3140),f"at {hfh}",'small')
    recapimg.paste(messageperyear.resize((800,400)),(0,2730))
    recapimg.paste(messagepermonth.resize((800,400)),(800,2730))
    recapimg.paste(messagepertime.resize((800,400)),(0,3235))
    drawtext((400,3140),f"on {hfd}",'small')
    recapimg.paste(messageperdow.resize((800,400)),(800,3235))
    recapimg.paste(datehrgraph.resize((800,400)),(0,4120))
    drawtext((500,4120),"Look at this heatmap!\n<--","small","center",surface=rcap)
    recapimg.paste(editsgraph.resize((800,400)),(1588,4100))
    if len(editspeople)>0:
        drawtext((1988,4120),f"Looks like {list(editspeople.keys())[0]}\nhad to fix up\nmost of their messages",'small')
    else:
        drawtext((1988,4120),f"Looks like everyone's\nmessages are perfect!",'small')
    drawtext((0,3640),f"You had the most conversation on {hfday}",'small')
    recapimg.paste(messageperday.resize((1600,400)),(0,3720))

    #Wordcloud
    drawtext((500,0+2245*2),"Here's a \nwordcloud of all the \nconversations","small","center",surface=rcap)
    recapimg.paste(wc1.resize((1000,500)),(0,0+2245*2))
    drawtext((500,500+2245*2),"Here's a \nwordcloud of all the \nfirst words in a message","small","center",surface=rcap)
    recapimg.paste(wc2.resize((1000,500)),(0,500+2245*2))
    drawtext((500,1000+2245*2),"Here's a","small","center",surface=rcap)
    drawtext((500,1050+2245*2),"graph of the TOP emojis","small","center",surface=rcap)
    drawtext((500,1100+2245*2),"used","small","center",surface=rcap)
    recapimg.paste(emograph.resize((1000,500)),(0,1000+2245*2))
    # drawline(1000+2245*2,rcap)
    

    #firsts
    if recapname.get()!='All':
        drawtext((2188,1150+2245*2),f"Started {firstchats[recapname.get()]*100/sum(firstchats.values()):.1f}%\nof the days","small","center",surface=rcap)
        drawtext((2188,1750+2245*2),f"Ended {lastchats[recapname.get()]*100/sum(lastchats.values()):.1f}%\nof the days","small","center",surface=rcap)
    else:
        drawtext((2188,1150+2245*2),f"Started MOST\n of the days","small","center",surface=rcap)
        drawtext((2188,1750+2245*2),f"Ended MOST\n of the days","small","center",surface=rcap)
    drawtext((2188,1100+2245*2),f"{list(firstchats.keys())[0]}","small","center",surface=rcap)
    recapimg.paste(firstgraph.resize((1200,600)),(1588,1100+2245*2))
    drawtext((2188,1700+2245*2),f"{list(lastchats.keys())[0]}","small","center",surface=rcap)
    recapimg.paste(lastgraph.resize((1200,600)),(1588,1700+2245*2))
    # drawtext((-20,1000),"Here are some other linguistic statistics","small","center",surface=rcap) #Which has some problems
    # wordlist=set() # NOTE to self, figure out how to define this
    # for i in message:
    #     for j in i.lower().split():
    #         if not any(l in j for l in [".com","http"]) and not any(d.isdigit() for d in j ):
    #             wordlist.add(j)
    # wordlist=sorted(sorted(list(wordlist)),key=len,reverse=True)
    # drawtext((-400,1100),"The TOP 3","small","center",surface=rcap)
    # drawtext((-400,1150),"longest words used are:","small","center",surface=rcap)
    # for index, word in enumerate(wordlist[:3]):
    #     if len(word)>20:
    #         wordlist[index]=word[:20]+"..."
    # for index, word in enumerate(wordlist[:3]):
    #     if word.isascii():
    #         rcap.text((100,1250+index*80),f"{index+1}.{word}",fill=(15,208,17), font=ImageFont.truetype(canvafont,50),stroke_width=10, stroke_fill='white')
    #     else:
    #         rcap.text((100,1250+index*80),f"{index+1}.{word}",fill=(15,208,17), font=ImageFont.truetype(kaiti,30),stroke_width=10, stroke_fill='white')
    # drawtext((400,1100),f"There is a total of","small","center",surface=rcap)
    # drawtext((400,1150),f"{len(wordlist)}","small","center",surface=rcap)
    # drawtext((400,1200),f"UNIQUE words used","small","center",surface=rcap)

    #punctuation
    puncdict={}
    for m in message:
        for c in m:
            if c in punc:
                if c in puncdict:
                    puncdict[c]+=1
                else:
                    puncdict[c]=1
    puncdict=dict(sorted(puncdict.items(), key=lambda item: item[1],reverse=True))
    plt.clf()
    fig,ax=plt.subplots(figsize=(20,10))
    ax.barh(list(puncdict.keys()),list(puncdict.values()),color=(15/255,208/255,17/255))
    ax.bar_label(ax.containers[0], label_type='edge')
    ax.set_xlabel('Punctuation')
    ax.set_ylabel('Count')
    ax.set_title('Punctuations used',fontsize=60)
    ax.invert_yaxis()
    fig.canvas.draw()
    puncgraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
    plt.close()
    drawtext((0,1600+2245*2),f"There is a total of {sum(puncdict.values())} punctuations* used","small","center",surface=rcap)
    recapimg.paste(puncgraph.resize((1200,600)),(0,1700+2245*2))
    # drawline(1500,rcap)
    #chain stuff
    if recapname.get() =="All":
        recapimg.paste(chaingraph.resize((1200,600)),(1588,0+2245*2))
        drawtext((2188,0+2245*2),f"{list(chaindict.keys())[0]}\nHad the \n LONGEST\n CONSECUTIVE\n message chain","small","center",surface=rcap)
        drawtext((1588,600+2245*2),f"{list(chaindict.keys())[0]}'s chain started on {daytime[chainend-maxchainlen]}","small","center",surface=rcap)
        rcap.rounded_rectangle((50+1588,750+2245*2,1588+1588/2,900+2245*2),fill=(217,253,211),radius=10)
        rcap.rounded_rectangle((50+1588+1588/2,750+2245*2,1588*2,900+2245*2),fill=(217,253,211),radius=10)
        if message[chainend-maxchainlen]=='':
            drawtext((75+1588,770+2245*2),'<MEDIA OMITTED>','msg',surface=rcap)
        drawtext((75+1588,770+2245*2),message[chainend-maxchainlen],'msg',surface=rcap)
        drawtext((75+1588,750+2245*2),f"~{user[chainend-1]}",'name','center',surface=rcap)
        drawtext((1588/2-55+1588,750+150+2245*2),f'{hr[chainend-maxchainlen]}:{min[chainend-maxchainlen]}','time','center',surface=rcap)
        if message[chainend-1]=='':
            drawtext((75+1588+1588/2,770+2245*2),'<MEDIA OMITTED>','msg',surface=rcap)
        drawtext((75+1588+1588/2,770+2245*2),message[chainend-1],'msg',surface=rcap)
        drawtext((75+1588+1588/2,750+2245*2),f"~{user[chainend-1]}",'name','center',surface=rcap)
        drawtext((1588-55+1588,750+150+2245*2),f'{hr[chainend-1]}:{min[chainend-1]}','time','center',surface=rcap)
    else: #My most inefficient code yet.
        drawtext((1588,0+2245*2),f"{recapname.get()}'s\nLONGEST UNINTERRUPTED\nmessage chain was","small","center",surface=rcap)
        drawtext((1588,200+2245*2),f"{chaindict[recapname.get()]}","big","center",surface=rcap)
        drawtext((1588,400+2245*2),f"messages long!","small","center",surface=rcap)
        drawtext((1588,600+2245*2),f"{recapname.get()}'s chain started on {dateclone.to_list()[userchaininfo-chaindict[recapname.get()]]}","small","center",surface=rcap)
        rcap.rounded_rectangle((50+1588,750+2245*2,1588+1588/2,900+2245*2),fill=(217,253,211),radius=10)
        rcap.rounded_rectangle((50+1588+1588/2,750+2245*2,1588*2,900+2245*2),fill=(217,253,211),radius=10)
        if messageclone[chainend-maxchainlen]=='':
            drawtext((75+1588,770+2245*2),'<MEDIA OMITTED>','msg',surface=rcap)
        drawtext((75+1588,770+2245*2),messageclone[chainend-maxchainlen],'msg',surface=rcap)
        drawtext((75+1588,750+2245*2),f"~{recapname.get()}",'name','center',surface=rcap)
        drawtext((1588/2-55+1588,750+150+2245*2),f'{dateclone.dt.strftime("%H").to_list()[chainend-maxchainlen]}:{dateclone.dt.strftime("%M")[chainend-maxchainlen]}','time','center',surface=rcap)
        if messageclone[chainend-1]:
            drawtext((75+1588+1588,770+2245*2),'<MEDIA OMITTED>','msg',surface=rcap)
        drawtext((75+1588+1588/2,770+2245*2),messageclone[chainend-1],'msg',surface=rcap)
        drawtext((75+1588+1588/2,750+2245*2),f"~{recapname.get()}",'name','center',surface=rcap)
        drawtext((1588-55+1588,750+150+2245*2),f'{dateclone.dt.strftime("%H").to_list()[chainend-1]}:{dateclone.dt.strftime("%M")[chainend-1]}','time','center',surface=rcap)
    drawtext((1200,650+2245*2),f"It started with:","small","left",surface=rcap)
    drawtext((2100,650+2245*2),f"And ended with:","small","left",surface=rcap)
    # for groups only
    drawline(1700+2245*2+600)
    drawtext((0,900+2245*2+1500),f"Here's some group exclusive stats!",'small',surface=rcap)
    if isgroup:
        #Changes
        namechange=systemtable.loc[systemtable.msg.str.match('.+"[^"]+"$')]
        drawtext((0,1000+2245*2+1500),f"Times change, and so did your chat",'small',surface=rcap)
        drawtext((0,1100+2245*2+1500),f"The description was changed {len(systemtable.loc[systemtable.msg.str.contains('changed the group description')])} times...",'small',surface=rcap)
        drawtext((0,1200+2245*2+1500),f"The icon was changed {len(systemtable.loc[systemtable.msg.str.contains('pinned')])} times...",'small',surface=rcap)
        drawtext((0,1300+2245*2+1500),f"and there exists a total of {len(namechange)} names for this chat",'small',surface=rcap)
        drawtext((0,1400+2245*2+1500),f"Do you still remember them?",'small',surface=rcap)
        i=1
        for m,d in list(zip(namechange.msg.to_list(),namechange['d&t'].to_list())):
            drawtext((0,1450+i*50+2245*2+1500),f"""{re.findall('"[^"]+"$',m)[0]}     {d}""","small",surface=rcap)
            i+=1
        
        # Pings
        pings=re.findall("\u2068(.+?)\u2069",''.join(message))
        pingcount={}
        for i in pings:
            if i in pingcount:
                pingcount[i]+=1
            else:
                pingcount[i]=1
        pingcount=dict(sorted(pingcount.items(), key=lambda item: item[1],reverse=True))
        plt.clf()
        fig,ax=plt.subplots(figsize=(20,10))
        ax.barh(list(pingcount.keys()),list(pingcount.values()),color=(15/255,208/255,17/255))
        ax.bar_label(ax.containers[0], label_type='edge')
        ax.set_xlabel('Person pinged')
        ax.set_ylabel('Pings')
        ax.set_title(f'Pings in {group}',fontsize=60)
        ax.invert_yaxis()
        fig.canvas.draw()
        pinggraph=Image.fromarray(np.array(fig.canvas.renderer.buffer_rgba()))
        plt.close()
        if len(pingcount)>0:
            drawtext((2188,1000+2245*2+1400),f"{list(pingcount.keys())[0]}","small","center",surface=rcap)
            drawtext((2188,1050+2245*2+1400),f"Was pinged 🔔 \nthe most","small","center",surface=rcap)
        else:
            drawtext((2188,1000+2245*2+1400),f"Pretty silent\naround here 👀","small","center",surface=rcap)
        recapimg.paste(pinggraph.resize((1200,600)),(1588,1000+2245*2+1400))

        #Democracy
        polls=filteredtable.loc[filteredtable.type=="POLL"]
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
        if pollcount>0:
            drawtext((1588,1800+2245*2+1400),f"Yeah! Democracy 🗳","small","center",surface=rcap)
            drawtext((1588,2000+2245*2+1400),f"This was the most popular option, do you remember this poll?","small","center",surface=rcap)
            drawtext((1588,2050+2245*2+1400),topoptionpoll,"small","center",surface=rcap)
            drawtext((1588,2100+2245*2+1400),topoption,"small","center",surface=rcap)
        else:
            drawtext((1588,1800+2245*2+1400),f"Not so democratic around here eh? -_-","small","center",surface=rcap)
        drawtext((1588,1850+2245*2+1400),f"A total of {sum(votes)} votes was casted","small","center",surface=rcap)
        drawtext((1588,1900+2245*2+1400),f"across {sum(numoptions)} options","small","center",surface=rcap)
        drawtext((1588,1950+2245*2+1400),f"in {pollcount} polls","small","center",surface=rcap)

    # Finishing up
    finalbg=recapimg
    if not isgroup:
        finalbg=finalbg.crop((0,0,1588*2,1700+2245*2+600))
    # tkinter stuff
    if recapname.get()=="All":
        complete.config(text=f'Recap of {group} Complete!')
    else:
        complete.config(text=f'Recap of {group} ({recapname.get()}) Complete!')
    complete.grid(row=5,column=0)
    

#tkinter window
@errorcatcher
def selectxt(): #more than a file at a time now! Yeah!
    global txtfile, filename,names,directory,recapbutton
    if not bool(txtfile):
        recapbutton=tk.Button(root,text='Recap Whatsapp',image=mascots[1],font=(canvafont,17),fg='#0fd012',bg='light green',compound=tk.LEFT,command=massrecap)
        recapbutton.grid(row=4,column=0)
    txtfile=filedialog.askopenfilenames(initialdir=directory,title='Select WhatsApp Text File',filetypes=(("Text Files",'*.txt'),))
    print(txtfile)
    if len(txtfile)==0:
        return
    filename.grid(row=3,column=0)
    if len(txtfile)>1:
        filename.config(text= f'{len(txtfile)} files have been selected')
        tf=txtfile[0]
        directory=tf[:-tf[::-1].index('/')]
        namefilter.config(state='disabled')
        previewimage.config(state='disabled')
        saveimage.config(state='disabled')
        recapbutton.config(command=massrecap)
    elif len(txtfile)==1:
        tf=txtfile=txtfile[0]
        filename.config(text=tf[-tf[::-1].index('/'):] +'\nhas been selected')
        directory=tf[:-tf[::-1].index('/')]
        namefilter.config(state='normal')
        previewimage.config(state='normal')
        saveimage.config(state='normal')
        recapbutton.config(command=threading.Thread(target=recapfunc).start)
        if len(names)!=0:
            names.clear()
        with open(txtfile, 'r',encoding='utf-8') as chats:
            for chat in chats.readlines():
                try:
                    if chat[2 and 5] == '/' and chat[20:chat.index(':',20)] not in names:
                        names.append(chat[20:chat.index(':',20)])
                except (IndexError, ValueError): 
                    continue
            chats.close()
        names=['All']+sorted(names)
        recapname.set('All')
        #IDK how, but it works
        # namefilter['menu'].delete(0, 'end')
        # Insert list of new options (tk._setit hooks them up to var)
        # for i in names:
            # namefilter['menu'].add_command(label=i, command=tk._setit(recapname, i))
        namefilter.config(values=names)
        return txtfile # What was this for?
@errorcatcher
def imgshow():
    global finalbg
    finalbg.show()
@errorcatcher
def saverecap():
    global finalbg
    if recapname.get()=="All":
        finalbg.save(f"{group} Whatsapp Recap.png")
    else: 
        finalbg.save(f"{group} ({recapname.get()}) Whatsapp Recap.png")
    messagebox.showinfo("Saved!", "What the title says! :D")
Title=tk.Label(root,text="Whatsapp Recap",font=(canvafont,50), fg='#0fd012').grid(row=0,column=0)
mascot1=tk.Label(root,image=mascots[0]).grid(row=1,column=0)
select= tk.Button(root,text='Select WhatsApp Text File',font=(canvafont,17),fg='#0fd012',bg='light green',image=mascots[2],compound=tk.LEFT,command=selectxt)
select.grid(row=2,column=0)
previewimage=tk.Button(root,text="Preview Image",image=mascots[3],font=(canvafont,17),fg='#0fd012',bg='light green',compound=tk.LEFT,command=imgshow)
saveimage=tk.Button(root,text="Save Recap",image=mascots[4],font=(canvafont,17),fg='#0fd012',bg='light green',compound=tk.LEFT,command=saverecap)
previewimage.grid(row=6,column=0)
saveimage.grid(row=7,column=0)
#width adjustments
root.columnconfigure(0,weight=1)
for i in range(1,5):
    root.columnconfigure(i,weight=1)
#Instructions

def showinstructions():
    # It has acended due to space constraints
    secondwindow=tk.Toplevel()
    secondwindow.title('Instructions')
    secondwindow.geometry('1280x1080')
    # Guide https://github.com/flatplanet/Intro-To-TKinter-Youtube-Course/blob/master/full_scroll.py
    instructframe=tk.Frame(secondwindow)
    # row=10,column=1,columnspan=4, 
    instructframe.pack(fill='both',expand=1)
    instructcanvas=tk.Canvas(instructframe) #Because scroll bar can't be applied on a frame
    instructcanvas.pack(side='left', fill='both', expand=1)
    instructscrollbar=tk.Scrollbar(instructframe,orient='vertical',command=instructcanvas.yview)
    instructscrollbar.pack(side='right', fill='y')
    #Apparently I need to configure my canvas?
    # Configure The Canvas
    instructcanvas.configure(yscrollcommand=instructscrollbar.set)
    instructcanvas.bind('<Configure>', lambda e: instructcanvas.configure(scrollregion = instructcanvas.bbox("all")))
    #need another frame
    frameinframe=tk.Frame(instructcanvas)
    # Add that New frame To a Window In The Canvas
    instructcanvas.create_window((0,0), window=frameinframe, anchor="nw")
    #https://stackoverflow.com/questions/17355902/tkinter-binding-mousewheel-to-scrollbar
    def onmousewheel(event):
        instructcanvas.yview_scroll(-1 * int((event.delta / 120)), "units")
    frameinframe.bind_all('<MouseWheel>',onmousewheel)
    #TODO Realign the instructions
    Instructions_heading=tk.Label(frameinframe,text='\nInstructions',font=(canvafont,18),fg='#0fd012')
    Instructions= tk.Label(frameinframe,text="""
    1. Go to WhatsApp 
    2. Click the three dots at the top left of your selected WhatsApp chat group
    3. Click 'More' > 'Export Chat'
    4. Download the text file into the computer
    4. Go to this app
    5. Press 'Select WhatsApp Text File' and select a WhatsApp text file
    6. Press 'Recap WhatsApp'
    7. Wait 3s
    8. Now your WhatsApp Recap is ready! 
    9. Press 'Preview Image' to see the recap
    10. Press 'Save Recap' to save the recap into the computer if you like it :D"""
    ,justify='left',font=(canvafont,10),fg='#0fd012')
    Instructions2=tk.Label(frameinframe,text="""
    Additional Settings:
    There are 4 different setting:
    Name, Overall, Previous and Custom

    Name
    Select who you want to recap after selecting the text file

    Overall
    Recaps the whole text file. (Default)

    Previous
    Recaps previous
    Year, Month or day

    Custom
    Recaps any custom date and date range
    If ONLY Year or Month or day or hour is selected, that is what is recapped

    If Two catergories are selected, 
    For year and month, it just works like you think
    For year and day/hour, It recaps the range of days/hours selected between the years
    For month and day/hour, It recaps the range of days/hours selected between the months
    For day and hour, it recaps the range of hours selected within the days

    If Three Catergories are selected,
    For Year, Month and Day, it works like you think
    For Year, Month and Hour, It recaps the range of hours selected between the year and months
    For Year, Day and Hour, I can't be bothered, this is beyond useless
    For Month, Day and Hour, It recaps all the month, days and hours ranges given across all available 
    Whatsapp Years.

    If all are selected, it works like you think.

    Less recent dates at the top, more recent dates at the bottom
    Ensure both catergories are filled if the range functions are selected.
    """
    ,justify='left',font=(canvafont,10),fg='#0fd012')
    Instructions_heading.grid(column=0,row=0,columnspan=2)
    Instructions.grid(column=0,row=1,sticky='n')
    Instructions2.grid(column=1,row=1)

Instructbutton=tk.Button(root,text='Show Instructions',command=showinstructions)
Instructbutton.grid(row=9,column=1,columnspan=4)

#filter
prevfilter=tk.StringVar()
recapfilter=tk.IntVar()
recapfilter.set(1)
prev=["Year","Month","Day"]
prevfilter.set(prev[0])
def overall(idc='irdc'):
    global recaps, listofdays, rangerecaps, daterangeactive
    if recapfilter.get()==1:
        for r in recaps+rangerecaps:
            r.set("All")
        prevfilter.set("Year")
        yearfilter.grid_remove()
        monthfilter.grid_remove()
        dayfilter.grid_remove()
        hourfilter.grid_remove()
        year_header.grid_remove()
        month_header.grid_remove()
        day_header.grid_remove()
        hour_header.grid_remove()
        previousfilter.grid_remove()
        addrange.grid_remove()
        yearfilter2.grid_remove()
        monthfilter2.grid_remove()
        dayfilter2.grid_remove()
        hourfilter2.grid_remove()
        year_header2.grid_remove()
        month_header2.grid_remove()
        day_header2.grid_remove()
        hour_header2.grid_remove()
        addrange.config(text="+ Add Range")
        daterangeactive=False
        previousoption.grid(row=2,column=1,columnspan=4,sticky="news")
    if recapfilter.get()==2:
        for r in rangerecaps:
                r.set("All")
        yearfilter.grid_remove()
        monthfilter.grid_remove()
        dayfilter.grid_remove()
        hourfilter.grid_remove()
        year_header.grid_remove()
        month_header.grid_remove()
        day_header.grid_remove()
        hour_header.grid_remove()
        addrange.grid_remove()
        yearfilter2.grid_remove()
        monthfilter2.grid_remove()
        dayfilter2.grid_remove()
        hourfilter2.grid_remove()
        year_header2.grid_remove()
        month_header2.grid_remove()
        day_header2.grid_remove()
        hour_header2.grid_remove()
        addrange.config(text="+ Add Range")
        daterangeactive=False
        previousfilter.grid(row=2,column=3,sticky="W")
        previousoption.grid(row=2,column=2,sticky="E",columnspan=1)
        # if prevfilter.get()=="Overall":
        #     for r in recaps:
        #         r.set("All")
        if prevfilter.get()=="Year":
            recapyear.set(str(datetime.date.today().year-1))
            for r in recaps[1:]:
                r.set("All")
        elif prevfilter.get()=="Month":
            lastmonth=datetime.date.today().replace(day=1)-datetime.timedelta(days=1)
            recapyear.set(lastmonth.strftime('%Y'))
            recapmonth.set(lastmonth.strftime('%B'))
            for r in recaps[2:]:
                r.set("All")
        elif prevfilter.get()=="Day":
            lastday=datetime.date.today()-datetime.timedelta(days=1)
            recapyear.set(lastday.strftime('%Y'))
            recapmonth.set(lastday.strftime('%B'))
            recapday.set(lastday.strftime('%d'))
            recaphour.set("All")
    if recapfilter.get()==3:
        yearfilter.grid(row=5,column=1)
        monthfilter.grid(row=5,column=2)
        dayfilter.grid(row=5,column=3)
        hourfilter.grid(row=5,column=4)
        year_header.grid(row=4,column=1,pady=10)
        month_header.grid(row=4,column=2,pady=10)
        day_header.grid(row=4,column=3,pady=10)
        hour_header.grid(row=4,column=4,pady=10)
        addrange.grid(row=6,column=1,columnspan=4)
        previousfilter.grid_remove()
        previousoption.grid(row=2,column=1,columnspan=4,sticky="news")

def daterange():
    global daterangeactive
    if daterangeactive:
        yearfilter2.grid_remove()
        monthfilter2.grid_remove()
        dayfilter2.grid_remove()
        hourfilter2.grid_remove()
        year_header2.grid_remove()
        month_header2.grid_remove()
        day_header2.grid_remove()
        hour_header2.grid_remove()
        addrange.config(text="+ Add Range")
        daterangeactive=False
    else:
        yearfilter2.grid(row=8,column=1)
        monthfilter2.grid(row=8,column=2)
        dayfilter2.grid(row=8,column=3)
        hourfilter2.grid(row=8,column=4)
        year_header2.grid(row=7,column=1,pady=10)
        month_header2.grid(row=7,column=2,pady=10)
        day_header2.grid(row=7,column=3,pady=10)
        hour_header2.grid(row=7,column=4,pady=10)
        addrange.config(text="- Rmf Range")
        daterangeactive=True 
        
for i in range (1,5):
    root.columnconfigure(i,minsize=100)
defautoption=tk.Radiobutton(root,text="Overall Recap (Default)",variable=recapfilter,value=1,command=overall)
previousoption=tk.Radiobutton(root,text="Recap Previous",variable=recapfilter,value=2,command=overall)
customoption=tk.Radiobutton(root,text="Custom Recap",variable=recapfilter,value=3,command=overall)
previousfilter=tk.OptionMenu(root,prevfilter,*prev,command=overall)
years=["All"]+listofyears
months=["All","January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November","December"]
days=["All"]+listofdays
hours=["All",'12AM','1AM', '2AM', '3AM', '4AM', '5AM', '6AM', '7AM', '8AM', '9AM', '10AM', '11AM', '12PM', '1PM', '2PM', '3PM', '4PM', '5PM', '6PM', '7PM', '8PM', '9PM', '10PM', '11PM']
year_header=tk.Label(root,text="Year")
month_header=tk.Label(root,text="Month")
day_header=tk.Label(root,text="Day")
hour_header=tk.Label(root,text="Hour")
namefilter=ttk.Combobox(root,textvariable=recapname)
namefilter.set("All")
yearfilter=tk.OptionMenu(root,recapyear,*years)
monthfilter=tk.OptionMenu(root,recapmonth,*months)
dayfilter=tk.OptionMenu(root,recapday,*days)
hourfilter=tk.OptionMenu(root,recaphour,*hours)
#Date Ranges
addrange=tk.Button(root,text="+ Add Range",command=daterange)
yearfilter2=tk.OptionMenu(root,recapyear2,*years)
monthfilter2=tk.OptionMenu(root,recapmonth2,*months)
dayfilter2=tk.OptionMenu(root,recapday2,*days)
hourfilter2=tk.OptionMenu(root,recaphour2,*hours)
year_header2=tk.Label(root,text="Year")
month_header2=tk.Label(root,text="Month")
day_header2=tk.Label(root,text="Day")
hour_header2=tk.Label(root,text="Hour")

namefilter.grid(row=0,column=1,columnspan=4,*names)
defautoption.grid(row=1,column=1,columnspan=4)
previousoption.grid(row=2,column=1,columnspan=4)
customoption.grid(row=3,column=1,columnspan=4)
def close():
    root.quit()
    root.destroy()
root.protocol("WM_DELETE_WINDOW", close)
root.mainloop()