import datetime
from pandas import DataFrame as df
import re
def to_pd(txtfile,group):
    ''' This function converts the Whatsapp text files to Pandas Dataframe
        to_pd(txtfile,group) --> returns DataFrame, groupname(str), isgroup(bool)
        
        returns False twice if input file is invalid
        '''
    user=[]
    chattype=[]
    message=[]
    dandt=[]
    input_val=re.compile("((?<!.)\d\d\/\d\d\/\d\d\d\d, \d\d:\d\d -)|(?<!.)\[\d{1,2}\/\d{1,2}\/\d{2}, \d:\d\d:\d\d.[A|P]M\]") #stricter requirements for input validation
    with open(txtfile, 'r',encoding='utf-8') as chats:
        # ? is for non-greedy and the one in round brackets is to make sure nothing is behind it
        ios=re.compile("(?<!.)\[.*?\]") #regex pattern for ios whatsapp export format
        android=re.compile("(?<!.)..\/..\/.*,.*?:.*?:") #These regex is used to separate human from system messages
        system=re.compile("(?<!.)..\/..\/.*,.*?:.*")
        chatlist=chats.readlines()
        if not input_val.match(chatlist[0]):
            return False,False
        if ios.match(chatlist[0]) : #Check for ios mode or not
            iosmode=True
            for chat in chatlist:
                if ios.match(chat.replace("\u200e",'')):
                    text=chat[chat.index(':',chat.index(']'))+2:-1]
                    user.append(chat[chat.index(']')+2:chat.index(':',chat.index(']'))])
                    dandt.append(datetime.datetime.strptime(chat[chat.index('[')+1:chat.index(']')], "%d/%m/%y, %I:%M:%S %p"))
                    if text=="\u200e<Media omitted>" or text=="\u200evideo omitted" or text=="\u200eimage omitted" or text=='\u200esticker omitted' or 'document omitted' in text:
                        message.append('')
                        chattype.append('MEDIA')
                    elif text=="\u200ePOLL:":
                        message.append(text)
                        chattype.append('POLL')
                    elif "This message was deleted."==text or "You deleted this message."==text:
                        message.append('')
                        chattype.append('TEXT')
                    else:
                        message.append(text)
                        chattype.append('TEXT')
                else:
                    message[-1]+=chat
                #ends here
            chats.close()
            table=df({'user':user,'type':chattype,"msg":message,"d&t":dandt})
            group=table.iloc[0]['user'] # Technically I don't need this for Android exports... right?
            if table.user.nunique()>2:
                table.loc[table.user==table.iloc[0]['user'],'user']='System'
                table.loc[table.user=='System','type']='LOG'
        else:
            for chat in chatlist:
                if android.match(chat):
                    text=chat[chat.index(':',20)+2:-1]
                    user.append(chat[20:chat.index(':',20)])
                    dandt.append(datetime.datetime.strptime(chat[:17], "%d/%m/%Y, %H:%M"))
                    if text=='This message was deleted':
                        message.append('')
                        chattype.append("TEXT")
                    elif text=='<Media omitted>':
                        message.append('')
                        chattype.append("MEDIA")
                    elif text=='POLL:':
                        message.append('')
                        chattype.append("POLL")
                    else:
                        #to remove the \n at the end
                        message.append(text)
                        chattype.append("TEXT")
                else: 
                    if system.match(chat):
                        user.append("System")
                        dandt.append(datetime.datetime.strptime(chat[:17], "%d/%m/%Y, %H:%M"))
                        message.append(chat[chat.index('-')+2:])
                        chattype.append("LOG")
                        continue
                    else:
                        try:
                            if message[-1][-1]!="\n":
                                message[-1]+="\n" #To add back the removed \n
                        except IndexError: # for images I would assume?
                            pass
                        message[-1]+=chat
            chats.close()
            table=df({'user':user,'type':chattype,"msg":message,"d&t":dandt})
    #Group Checker
    if table.loc[table.type=="LOG"].msg.str.contains("created group").sum().any(): #Lazy check
        isgroup=True
    else:
        isgroup=False
    return table,group,isgroup