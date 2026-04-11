#!/usr/bin/env python3
# Copyright 2026 DWARF Debugging Information Format Committee
#
# this is a simple scanner to find tex commands
# so such lines can be recognized and ignored
# in dwhyper.py

# The words this prints contain stuff that are 
# not really tex commands. One must edit that output by hand.

import sys
import os
import os.path
import re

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

if __name__ == "__main__":
    debug = False
    if len(sys.argv) > 1: 
         if sys.argv[1] == "debug":
             debug = True
             print("Debug, testing")
    read_all_args(debug)
