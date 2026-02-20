#!/usr/bin/env python3
# Copyright 2026 DWARF Debugging Information Format Committee
#
# Looks at dwarfnamecmds.tex(+) to find all the commands
# And sees what is actually used and whether references
# have definitions.
# The initial implementation just *assumes* it is run from the tools
# directory and the file names are built in to the source here.
#
# Run as (for example)
#   python dwtarg.py
# Or, for testing with tiny input files: 
#   python dwtarg.py debug

# Much debug print() is left in place, commented out.
# Most with the string 'dadebug' to identify debugging
# details are printed.

import sys
import os
import os.path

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

def  searchtarg(f,fdict ,targdict):
    try:
        file = open(f, "r",encoding="utf-8")
    except IOError as message:
        print("File could not be opened: ", f)
        sys.exit(1)
    linenum = 0
    #keys = fdict.keys()
    #print("dadebug File ",f,keys);
    while 1:
        found = False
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
        #print("dadebug search line",l)
        if len(l) < 4:
            #print("dadebug empty line")
            continue
        tcount = l.count("TARG") + l.count("MARK")
        if tcount == 0:
            continue
        line = l
        settargs(f,tcount,line,linenum,fdict,targdict)

def readallnames(f, fdict):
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
        #print("data ",l)
        if not l.startswith("\\newdwfnamecommands{"):
            #print("dadebug start",l)
            continue
        l2 = l.split("{")
        if len(l2) < 3:
            print("Bad string?", l, " line:", linenum, "in", f)
            continue
        #print("dadebug l2 ",l2)
        l3 = l2[1].split("}")
        named = "\\" + l3[0]
        #print("dadebug l3 ",named)
        if len(l3) < 1:
            print("Bad follower?", l3, " line:", linenum, "in", f)
            continue
        #print("dadebug found ", named)
        e = fdict.get(named, False)
        if not e:
            fdict[named] = (f, linenum)
            #print("dadebug insert ",named)
        else:
            oldf = e[0]
            oldline = e[1]
            print("Duplicate fdict  was ", oldf, oldline, "new ", f, linenum)
    print("Dict size:",len(fdict))
    #for e in fdict.keys():
    #    print("Entry",e)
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


def read_all_args(debug):
    filelist1 = []
    filelist2 = []
    baselist1 = []
    baselist2 = []
    dwname    = {}
    dwtarg    = {}
    basetarg = ""
    if debug :
        baselist1 = ["testname.tex"]
        baselist2 = ["testtarg.tex","testtargb.tex"]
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
        print("No files specified to refer.py, internal error.")
        sys.exit(1)
    for f in filelist1:
        readallnames(f, dwname)
    for f in filelist2:
        searchtarg(f, dwname,dwtarg)
    findmissing(dwname,dwtarg)

if __name__ == "__main__":
    debug = False
    if len(sys.argv) > 1: 
         if sys.argv[1] == "debug":
             debug = True
             print("Debug, testing")
    read_all_args(debug)
