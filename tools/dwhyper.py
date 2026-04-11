#!/usr/bin/env python3
# Copyright 2026 DWARF Debugging Information Format Committee
#
# This version is for use against tex with
# \\hyperlinkx
# \\hyperlinki
# \\hypertargetx
# \\hypertargeti
# Which is new in early March 2026 after 
# removing livelink livelinki livetarg livetargi
# we double the \ above to make it reasonably printable.
 
# The implementation just *assumes* it is run from the tools
# directory and the file names are built in to the source here.
# Matches up livelink and livetargi to ensure orphans
# are reported.
#
# Run as (for example)
#   python3 dwhyper.py
# Or, for testing with tiny input files: 
#   python3 dwhyper.py debug



# Much debug print() is left in place, commented out.
# Most with the string 'dadebug' to identify debugging
# details are printed.

import sys
import os
import os.path
import re

def findmissing(fdict,targdict):
    print("");
    print("Noting duplicate MARK/TARG and missing MARK/TARG")
    #print("dadebug fdict.keys",fdict.keys())
    for k in fdict.keys():
        checkfor = k
        #print("dadebug Check targdict for key",k)
        cur = targdict.get(checkfor,False)
        if not cur:
            print("Missing MARK/TARG of",checkfor);
        else:
            (firstn,firstf,firstline) = targdict[checkfor]
            if firstn == 1:
                # Normal. Good
                pass
            elif firstn == 0: 
                print("MARK/TARG but no definition:",checkfor,"file ",\
                    firstf,firstline)
                pass
            else:
                print("Multiple MARK/TARG",checkfor,"count:",firstn,firstline)

    for k in targdict.keys():
        (n,f,l) = targdict[k]
        fdentry= fdict.get(k,False)
        if not fdentry:
            print("MARK/TARG but no definition:",k,"file ",f,l)
        

#  We will find one such likely target if we can.
#  We will find, we hope a name that *would* be a definition name,
#  meaning it will not have the TARG part.
#  n is the number if items with TARG
def findtarg(l,n):
    foundtype = False
    allguess = []
    guessname = False
    #print("dadebug findtarg l",l)
    p = ["TARG","MARK"]
    for pname in p:
        parts = l.partition(pname)
        if not len(parts[1]) == 4:
            #print("dadebug parts 1 ",parts[1])
            # Not on the line at all... nothing left
            continue
        lookin = parts[0]
        try:
            leftend = lookin.rindex("\\DW")
        except ValueError:
            #print("dadebug value error");
            continue
        #print("dadebug leftend",leftend," str ",lookin) 
        foundtype = pname
        guessname = lookin[leftend:]
        return guessname,parts[2],pname
    if not guessname:
        return False,l,pname
    #print("dadebug findtarg string",guessname, "rest of line",parts[2])
    return guessname,parts[2],pname

# Really for both links and targets
def settargs(f,tcount,line,linenum,fdict,targdict):
    #print("dadebug settargs line",line,tcount)
    #keys = fdict.keys()
    for n in range(tcount):
        found = False
        tname,linenext,MT = findtarg(line,n);
        if not tname:
            #print("dadebug no tname in line ",line)
            continue
        #print("dadebug tname ",tname,"mark/targ:",MT,"linenext:",linenext)
        checkfor = tname
        #print("dadebug checkfor ",checkfor)
        #checkfor = targname(tname)
        curtarg = targdict.get(checkfor,False)
        curfound = fdict.get(checkfor,False)
        #print("dadebug curtarg",curtarg)
        #print("dadebug curfound",curfound)
        if curfound and curtarg:
            (firstn,firstf,firstline) = curtarg
            #print("Duplicated",checkfor,"count",firstn+1,"file",f,linenum)
            targdict[checkfor] = (firstn+1,firstf,firstline)
            line = linenext
            found = True
            continue
        if curfound: 
            # only in fdict
            #print("Found, only in fdict",checkfor,"count",1,"file",f,linenum)
            targdict[checkfor] = (1,f,linenum) 
            found = True
        elif curtarg:
            (firstn,firstf,firstline) = curtarg
            targdict[checkfor] = (firstn+1,firstf,firstline)
            # only in targdict
            #print("dadebug only targdict, do nothing");
            pass
        else:
            targdict[checkfor] = (0,f,linenum) 
            #print("dadebug Nowhere, set targ, zero count")
            found = True
        line = linenext
    #if not found:
    #    print("dadebug Not found checkfor, set count 0",checkfor)
    #    targdict[checkfor] = (0,f,line) 
    return 

# This associates a class name with a livelinki and its target
# so we can follow the class to figure the livelink
# for example:
#\newcommand{\CLASSloclist} {\livelinki{chap:classloclist}...
#\newcommand{\DWOPbregfour}{\hyperlink{chap:DWOPbregn}{DW\_OP\_breg4}}		%
##	\newcommand{\DWOPbregfive}{\hyperlink{chap:DWOPbregn}{DW\_OP\_breg5}}		%
#	\newcommand{\DWOPbregeleven}{\hyperlink{chap:DWOPbregn}{DW\_OP\_breg11}}	%
#    \newcommand{\DWOPbregtwelve}{\hyperlink{chap:DWOPbregn}{DW\_OP\_breg12}}	%
#    \newcommand{\DWOPlittwo}{\hyperlink{chap:DWOPlitn}{DW\_OP\_lit2}}	

linkset =[("{\\hyperlinki{","\\hyperlinki"),
    ("{\\hyperlinkx{","\\hyperlinkx"),
    ("{\\hyperlink{","\\hyperlink")]
 

#  zero or one of these links will be found
#Return: (ok,lf,ti,rest,foundstr) 
def findvalidpartition(c3,classname,f,linenum):
    #print("dadebug find partition ",l);
    for (lli,lliprintable) in linkset:
        (lf,ti,rest) = c3.partition(lli)
        if not ti == lli:
           continue
        else:
           print("Found lliprintable",lliprintable)
           return (True,lf,ti,rest,lliprintable)

    #\newcommand{\DWOPbregtwo}{\hyperlink{chap:DWOPbregn}{DW\_OP\_breg2}}
    #\\newcommand{\\DWFORMaddrxNand} {\\DWFORMaddrxone, \\DWFORMaddrxtwo, \\DWFORMaddrxthree{} and \\DWFORMaddrxfour}
    #\newcommand{\DWOPlittwo}{\hyperlink{chap:DWOPlitn}{DW\_OP\_lit2}} 
    print("CHECKME Missing any like ",lliprintable,"for",classname,f,linenum)
    return (False,False,False,False,False)

def readlinkclasses(f, classdict):
    #inmarketc = False
    chapnamedict = {}
    try:
        file = open(f, "r",encoding="utf-8")
    except IOError as message:
        print("File could not be opened: ", f)
        sys.exit(1)
    linenum = 0
    while 1:
        try:
            rec = file.readline()
        except EOFError:
            break
        if len(rec) < 1:
            # eof
            break
        linenum = linenum + 1
        l = rec.strip()
        print("data ",l)
        if l.startswith("%"):
            continue
        if not l.startswith("\\newcommand{"):
            continue
        
        #\newcommand{\CLASSaddress} {\hyperlinki{chap:classaddress}{
        (h,brace,rest) = l.partition("{")
        if len(rest) < 3:
            continue
        c = rest
        # 
        #print("dadebug after {",c);
        (classname,rb,resta) = c.partition("}")
        if rb == "" and resta == "": 
            #print("ERROR: 
            print("Partition says bad ", c, " line:", linenum, "in", f)
            continue
        print("dadebug classname ",classname);
        print("dadebug after classname",resta);
        rbrace = "}"
        (c3,rb,restb) = resta.partition(rbrace)
        if not rb == rbrace:
            #print("ERROR incomplete command, no }",classname,f,linenum);
            continue
        if rb == "" and restb == "": 
            #print("PartionB says bad", resta, \
            #" line:", linenum, "in", f)
            continue
        #print("dadebug c3 ",c3);
        #print("dadebug after } restb:",restb);
        
        (ok,lf,ti,rest,lliprintable) = findvalidpartition(c3,classname,f,linenum)
        if not ok:
            continue
        #print("dadebug ti ",ti," rest",rest)    
        l3 = rest.split("}")
        chapname = l3[0]
        chn = chapnamedict.get(chapname,False)
        if chn:
            (oldclname,oldf,oldline) = chn
            #print("ERROR previous use of chaptername",chapname,oldclname,oldf,oldline)
            #print("ERROR current use of chaptername",chapname,classname,f,linenum)
        else:
            chapnamedict[chapname] = (classname,f,linenum)
        #print("dadebug l3 ",chapname)
        if len(l3) < 1:
            print("ERROR: chapter name not identified at line ",\
                 linenum,"in",f)
            continue
        #print("dadebug found ", named)
        e = classdict.get(classname, False)
        if not e:
            classdict[classname] = (chapname,f, linenum,lliprintable)
            #print("dadebug classdict ",classname,chapname,f,linenum)
        else:
            print("SUSPECT Duplicate ",classname,chapname,f,linenum,lliprintable)
            oldchap,oldfile,oldline,oldlliprintable = e;
            print("SUSPECT original classname  was ",\
                oldchap,oldfile,oldline,oldlliprintable)
    print("Class dict size:",len(classdict))
    for e in classdict.keys():
        print("Entry",e,"=", classdict[e])
    print("")
    file.close()


def buildfilepaths(files, basetarg):
    outlist = []
    prefix = ""
    for f in files:
        prefix = ""
        if len(basetarg) > 0:
            prefix = basetarg
        else:
            prefix = os.path.join("..", "latexdoc", "")
        outlist += [prefix + f]
    return outlist

# Done once at startup, used many times.
global leadinga
leadinga = re.compile(r'^[A-Za-z]*')
# Use that fixed compiled search to
# get the CLASS name.
def leadingalpha(s):
    #global leadinga
    m = leadinga.search(s)
    len = m.end(0)
    out = s[0:len]
    return out
leadingaone = re.compile(r'^[A-Za-z\\]*')
# Use that fixed compiled search to
# get the CLASS name.
def leadingalphaone(s):
    #global leadinga
    #print("leadingalphaoneinput is ",s)
    m = leadingaone.search(s)
    len = m.end(0)
    if int(len) < 2:
        return  
    out = s[0:len]
    if out.startswith("\\DW"):
        return
    if out.startswith("\\HFN"):
        return
    if out.startswith("\\HFT"):
        return
    if out[0] == "\\":
        print(out)
    #print("leadingalphaone is ",m)

#  Returns list of \ names in context, does not try to interpret them.
#  Caller will interpret
def findrefdef(l,f,linenum):
    reflist = []
    done = False
    cur = l
    while not done:
        if len(cur) < 4:
            break;
    return reflist    
        


# Or \DWFORMaddrxNand{  (not \DWFORMaddrxNand) (just examples 
# for implicit livelinki.
#\livelinki{datarep:classmacptr}{macptr}{macptr class}
def check_linki(count,l,f,linenum,linkclasses,linki,linkt):
    done = False
    while not done:
        if len(l) < 4:
            break;
        llinki = "\\livelinki{"
        (left,lli,rest) = l.partition(llinki)
        # Now find the rest of the simple alpha characters following
        # CLASS.
        if not lli == llinki:
            l = rest
            continue
            #possibly implicit livelink
            #left,dw,rest = l.partition("\\DW")
            ##get rest of name
            #la = leadingalpha(rest)
            #if len(la) < 4:
            #    #print("Not Implicit link:len")
            #    l = rest
            #    break
            #lbrace = rest[len(la):len(la)+1]
            #finalname = dw + la
            ##print("rest",rest)
            ##print("la",la)
            ##print("len la",len(la))
            #if len(la) >= len(rest):
            #    #print("Not implicit link:len")
            #    l = rest
            #    break;
            #lbrace = rest[len(la):len(la)+1]
            ##print("dadebug  lbrace",lbrace,"rest", rest)
            ##print("dadebug lbrace",lbrace,"len",len(lbrace))
            #if lbrace == "{":
            #    #print("Found implicit link",rest);
            #    chapname = finalname
            #else:
            #    #print("Not implicit link (no {)",finalname)
            #    l = rest
            #    continue
        else:
            (l2,lli2,llname) = rest.partition("}") 
            chapname = l2
            rest = llname
        #classe = linkclasses.get(classname,False)
        #if classe:
        #(chapn,fname, ln,lliprintable) = classe
        #print("Check linki set",chapname,f,linenum)
        lli = linki.get(chapname,False)
        if lli:
            (count,fname,lnum) = lli
            #print("Another livelinki: original ",chapname \
            #    ,"count,fname,lnum)
            #print("Original livelinki at",f,linenum)
            #Using original name/num
            linki[chapname] = (count+1,fname,lnum)
            #print("Nth livelinki:",chapname,count+1,f,linenum)
        else:
            #print("New livelinki:",chapname,1,f,linenum)
            linki[chapname] = (1,f,linenum)
        #else:
        #    print("Error: Class",classname," is Unknown")
        l = rest

#\livetargi{chap:DWATrvaluereferenceofnonstaticmember}{}...
#\livetargi{chap:DWATcalllineofcallsite}{}{call line att...
#\livetarg{chap:DWATcalllineofcallsite}{}{call line att...
def check_targi(count,l,f,linenum,linkclasses,linki,linkt):
    #print("dadebug count",count)
    for n in range(count):
        ltargi = "\\livetargi{"
        ltargprinta = "\\livetargi"
        (left,lli,rest) = l.partition(ltargi)
        # Now find the rest of the simple alpha characters following
        # CLASS.
        if not lli == ltargi:
            ltargi = "\\livetarg{"
            ltargprinta = "\\livetarg"
            (left,lli,rest) = l.partition(ltargi)
            if not ltargi == lli:
                continue
        (l2,lli2,llname) = rest.partition("}")
        #print("l2 = ",l2)
        chapname = l2
        cht = linkt.get(chapname,False)
        #chi = linki.get(chapname,False)
        if cht:
            (count,ft,flinenum)  =cht
            print("Duplicate",ltargprinta,chapname,f,linenum,\
                "original from",ft,flinenum)
            linkt[chapname] = (count+1,ft,flinenum)
        else:
            #print("New linktarg",chapname,f,linenum,\
            #    "original from",f,linenum)
            linkt[chapname] = (1,f,linenum)
        l = llname


#class \CLASSaddress{} that address is the entry address;
#\DWATlocation           &0x02   &\CLASSlocexpr,
#\CLASSloclist
#\addtoindexx{location attribute} \\
#\DWATname                       &0x03   &\CLASSstring
def check_class_data(count,line,f,linenum,linkclasses,linki,linkt):
    linehead = line
    for n in range(count):
        cla = "\\CLASS"
        (left,classhead,rest) = line.partition(cla)
        # Now find the rest of the simple alpha characters following
        # CLASS.
        if cla == "":
            print("Impossible Error in partition by",cla," Give Up");
            return
        if not cla == classhead:
            print("Error in partition by",cla);
            line = rest
            continue
        la = leadingalpha(rest)
        classname = cla+la
        #print("Classname:",classname)
        classe = linkclasses.get(classname,False)
        if classe:
            (chapn,fname, ln,lliprintable) = classe
            #print("Check classdata linki set",chapn,f,linenum)
            lli = linki.get(chapn,False)
            if lli:
                (count,fname,lnum) = lli
                #print("Duplicate CLASS livelinki: original",\
                #    chapn ,count,fname,lnum)
                #print("Original livelinki at",f,linenum)
                linki[chapn] = (count+1,fname,lnum)
                #print("Updated livelinki: updated ",chapn \
                #    ,count+1,fname,lnum)
            else:
                linki[chapn] = (1,f,linenum)
        else:
            print("Error: Class",classname," is Unknown")
        line = rest


def doprintinitialword(l):
    l2 = l.strip()
    w = leadingalphaone(l2)

# Just finding 
def printinitialword(f):
    try:    
        file = open(f, "r",encoding="utf-8")
    except IOError as message:
        print("File could not be opened: ", f)
        sys.exit(1)
    linenum = 0 
    #print("matchlinks, file ",f)
    while 1:
        try:
            rec = file.readline() 
        except EOFError:
            break
        if len(rec) < 1:
            # eof
            break
        linenum = linenum + 1
        l = rec.strip()
        if l.startswith("%"):
            continue
        doprintinitialword(l)
    return


def matchlinks(f,linkclasses,linkref,linkdef):
    try:
        file = open(f, "r",encoding="utf-8")
    except IOError as message:
        print("File could not be opened: ", f)
        sys.exit(1)
    linenum = 0
    #print("matchlinks, file ",f)
    while 1:
        try:
            rec = file.readline()
        except EOFError:
            break
        if len(rec) < 1:
            # eof
            break
        linenum = linenum + 1
        l = rec.strip()
        if l.startswith("%"):
            continue
        #print("data ",l)

        rdlist = findrefdef(l,f,linenum) 
        if len(rdlist) < 1:
            continue;

        #if classcount:
        #    check_class_data(classcount,l,f,linenum,\
        #        linkclasses,linki,linkt)
        #
        # Look for explicit livelinki
        #if livelinkicount:
        #    check_linki(livelinkicount,l,f,linenum,\
        #       linkclasses,linki,linkt)
        # Look for explicit livetargi
        #if livetargicount:
        #    check_targi(livetargicount,l,f,linenum,\
        #        linkclasses,linki,linkt)

def showmissing(linkclasses,linki,linkt):
    linklist = []
    for s in linki.keys():
        (count,fname,lnum) = linki[s]
        linklist += [(s,"linki",count,fname,lnum)]

    for s in linkt.keys():
        (count,fname,lnum) = linkt[s]
        linklist += [(s,"linkt",count,fname,lnum)]
    print("Sum of entries",len(linklist))
    allb = sorted(linklist) 
    print(" ")
    #print("All items:")
    #for a in allb:
    #    print("Entry",a)
    previous = False
    mac = len(allb)
    b = []
    n = 0
    lisum = 0
    ltsum = 0
    while n < mac:
        e = allb[n]
        (chap,etype,count,f,linenum) = e;
        if n+1 >= mac:
            # in case last in allb is singleton
            # in case last in allb is singleton
            nchap = "junk"
        else:
            nxt = allb[n+1]
            (nchap,netype,ncount,nf,nlinenum) = nxt
        if chap == nchap:
            b += [e]
            b += [nxt]
            n += 2
        else:
            if etype == "linki":
                b += [e]
                x = (chap,"linkt",0,f,linenum)
                b += [x]
                n += 1
            else: #linkt
                x = (chap,"linki",0,f,linenum)
                b += [x]
                b += [e]
                n += 1
           
    print("All items paired:")
    #for a in b:
    #    print("Entry",a)
    n = 0
    lli = 0
    llt = 0
    mac = len(b)
    while n < mac:
        (chapi,etypei,counti,fi,linenumi) = b[n]
        (chapt,etypet,countt,ft,linenumt) = b[n+1]
        #print("chap:",chapi,counti,countt,n,n+1)
        if not chapi == chapt:
            printf("FAIL error somewhere",chapi,chapt);
            sys.exit(1)
        #print("chap:",chapi,counti,countt)
        lli += counti
        llt += countt
        if not counti:
            print("Missing livelinki: ",chapi)
            print("  target","at",ft,linenumt)
        if not countt:
            print("Missing livetarg[i]: ",chapt)
            print("  livelinki count",counti,"at",fi,linenumi,"etc")
        if countt > 1:
            print("Duplicated livetarg[i]",countt,\
               "first is",ft,linenumt)
        n += 2
    print("Total count of livelinki  ",lli)
    print("Total count of livetarg[i]",lli)
    print("Done")

def read_all_args(debug):
    filelist1 = []
    filelist2 = []
    baselist1 = []
    baselist2 = []
    linkclasses= {}
    linkref    = {}
    linkdef    = {}
    basetarg = ""
    if debug :
        baselist1 = ["hypercmds.tex"]
        baselist2 = ["hypera.tex","hyperb.tex"]
        basetarg = "./"
    else:
        baselist1 = ["dwarfnamecmds.tex"]
        baselist2 = [
            "dwarf6.tex",
            "generaldescription.tex",
            "attributesbytag.tex",
            "changesummary.tex",
            "compression.tex",
            "copyright.tex",
            "dataobject.tex",
            "datarepresentation.tex",
            "debugsectionrelationships.tex",
            #ignore this"dwarfchangebarpatch.tex",
            "dwarfexpressions.tex",
            "encodingdecoding.tex",
            "examples.tex",
            "foreword.tex",
            "gnulicense.tex",
            "introduction.tex",
            "otherdebugginginformation.tex",
            "pgfcmdsfornameindexfig.tex",
            "programscope.tex",
            "sectionversionnumbers.tex",
            "splitobjects.tex",
            "typeentries.tex",
        ]
    filelist1 = buildfilepaths(baselist1, basetarg)
    filelist2 = buildfilepaths(baselist2,basetarg)

    if len(filelist1) < 1:
        print("No files specified in filelist1 , internal error.")
        sys.exit(1)
    if len(filelist2) < 1:
        print("No files specified in filelist2, internal error.")
        sys.exit(1)
    #for f in filelist1:
    #    readlinkclasses(f, linkclasses)
    for f in filelist2:
        printinitialword(f); 
    #    matchlinks(f,linkclasses,linkref,linkdef)
    #showmissing(linkclasses,linkref,linkdef)

if __name__ == "__main__":
    debug = False
    if len(sys.argv) > 1: 
         if sys.argv[1] == "debug":
             debug = True
             print("Debug, testing")
    read_all_args(debug)
