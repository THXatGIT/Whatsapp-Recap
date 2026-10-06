# Message logs data
# FIDDLy DEE Fiddly dum here are the changes in your Chat this year.
import re
descchange=len(data.loc[data.msg.str.contains('changed the group description')])
pins=len(data.loc[data.msg.str.contains('pinned')])
namechange=re.findall('"[^"]+"$',''.join(data.msg.to_list()),flags=re.MULTILINE)