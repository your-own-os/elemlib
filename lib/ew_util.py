#!/usr/bin/python3
# -*- coding: utf-8; tab-width: 4; indent-tabs-mode: t -*-

import os
import sys
import imp
import time
import dbus
import json
import stat
import prctl
import ctypes
import struct
import shutil
import psutil
import socket
import hashlib
import logging
import traceback
import importlib
import subprocess
from gi.repository import GLib
from dbus.mainloop.glib import DBusGMainLoop


class EwUtil:

    @staticmethod
    def getFsEncoding(dirpath):
        # FIXME: returns the encoding of the filesystem which "dirpath" belongs to
        return "utf-8"

    @staticmethod
    def rotateLogCmdList(baseFilename, maxBytes, backupCount):
        return ["/usr/sbin/rotatelogs", "-f", "-n", str(backupCount), baseFilename, str(maxBytes) + "B"]

    @staticmethod
    def createRotateLogProcess(baseFilename, maxBytes, backupCount, outf):
        # rotate firstly
        for i in range(backupCount - 1, 0, -1):
            sfn = "%s.%d" % (baseFilename, i)
            dfn = "%s.%d" % (baseFilename, i + 1)
            if os.path.exists(dfn):
                os.remove(dfn)
            if os.path.exists(sfn):
                os.rename(sfn, dfn)
        dfn = baseFilename + ".1"
        if os.path.exists(dfn):
            os.remove(dfn)
        if os.path.exists(baseFilename):
            os.rename(baseFilename, dfn)

        # create process
        return subprocess.Popen(["/usr/sbin/rotatelogs", "-f", "-n", str(backupCount), baseFilename, str(maxBytes) + "B"], stdin=outf)

    @staticmethod
    def loadPythonFile(filename):
        # returns (mod-name,mod-object)
        modname = os.path.basename(filename).replace(".py", "").replace("-", "_")
        spec = importlib.util.spec_from_file(modname, filename)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return (modname, mod)

    @staticmethod
    def stdTmFmt():
        return "%Y-%m-%d %H:%M:%S"

    @staticmethod
    def procTerminate(proc):
        if proc.poll() is None:
            proc.terminate()

    @staticmethod
    def sqlInsertStatement(tableName, valueDict):
        return "INSERT INTO " + tableName + " (" + ",".join(valueDict.keys()) + ") VALUES ('" + "','".join(valueDict.values()) + "');"

    @staticmethod
    def mysqlPrivJson(password=None):
        if password is None:
            return '{"access":0}'
        else:
            # password_last_changed must be >0, or else mysql would force the user change his/her password
            return '{"access":0,"plugin":"mysql_native_password","authentication_string":"%s","password_last_changed":1}' % (EwUtil.mysqlPasswordHash(password))

    @staticmethod
    def mysqlPasswordHash(password):
        r = hashlib.sha1(password.encode("iso8859-1")).digest()
        r = hashlib.sha1(r).hexdigest()
        return '*' + r

    @staticmethod
    def readFile(filename, defaultContent=None):
        if not os.path.exists(filename) and defaultContent is not None:
            return defaultContent
        with open(filename) as f:
            return f.read()

    @staticmethod
    def rreplace(s, sub, dst, count):
        # https://stackoverflow.com/questions/9943504/right-to-left-string-replace-in-python
        return dst.join(s.rsplit(sub, count))

    @staticmethod
    def isPathOverlap(path, pathList):
        for p in pathList:
            if path == p or p.startswith(path + "/") or path.startswith(p + "/"):
                return True
        return False

    @staticmethod
    def cmdCall(cmd, *kargs):
        # call command to execute backstage job
        #
        # scenario 1, process group receives SIGTERM, SIGINT and SIGHUP:
        #   * callee must auto-terminate, and cause no side-effect
        #   * caller must be terminated by signal, not by detecting child-process failure
        # scenario 2, caller receives SIGTERM, SIGINT, SIGHUP:
        #   * caller is terminated by signal, and NOT notify callee
        #   * callee must auto-terminate, and cause no side-effect, after caller is terminated
        # scenario 3, callee receives SIGTERM, SIGINT, SIGHUP:
        #   * caller detects child-process failure and do appopriate treatment

        ret = subprocess.run([cmd] + list(kargs),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             universal_newlines=True)
        if ret.returncode > 128:
            # for scenario 1, caller's signal handler has the oppotunity to get executed during sleep
            time.sleep(1.0)
        if ret.returncode != 0:
            print(ret.stdout)
            ret.check_returncode()
        return ret.stdout.rstrip()

    @staticmethod
    def cmdCallWithInput(cmd, inStr, *kargs):
        ret = subprocess.run([cmd] + list(kargs),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             input=inStr, universal_newlines=True)
        if ret.returncode > 128:
            time.sleep(1.0)
        if ret.returncode != 0:
            print(ret.stdout)
            ret.check_returncode()
        return ret.stdout.rstrip()

    @staticmethod
    def writePidFile(filename):
        with open(filename, "w") as f:
            f.write(str(os.getpid()))

    @staticmethod
    def preparePersistDir(dirname, uid, gid, mode):
        if not os.path.exists(dirname):
            os.makedirs(dirname, mode)
            if os.getuid() != uid or os.getpid() != gid:
                os.chown(dirname, uid, gid)
        else:
            st = os.stat(dirname)
            if stat.S_IMODE(st.st_mode) != mode:
                os.chmod(dirname, mode)
            if st.st_uid != uid or st.st_gid != gid:
                os.chown(dirname, uid, gid)
                for root, dirs, files in os.walk(dirname):
                    for d in dirs:
                        os.lchown(os.path.join(root, d), uid, gid)
                    for f in files:
                        os.lchown(os.path.join(root, f), uid, gid)

    @staticmethod
    def prepareTransientDir(dirname, uid, gid, mode):
        EwUtil.forceDelete(dirname)
        os.makedirs(dirname, mode)
        if os.getuid() != uid or os.getpid() != gid:
            os.chown(dirname, uid, gid)

    @staticmethod
    def getUnixDomainSocketPeerInfo(sock):
        # returns (pid, uid, gid)
        pattern = "=iii"
        length = struct.calcsize(pattern)
        ret = sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, length)
        return struct.unpack(pattern, ret)

    @staticmethod
    def loadObject(filename, classname, *args):
        try:
            f = open(filename)
            m = imp.load_module(filename[:-3], f, filename, ('.py', 'r', imp.PY_SOURCE))
            objClass = getattr(m, classname)
            return objClass(*args)
        except Exception:
            raise Exception("syntax error")

    @staticmethod
    def is_method(obj, method_name):
        if not hasattr(obj, method_name):
            return False
        return callable(getattr(obj, method_name))

    @staticmethod
    def objpath(obj, level=1):
        t = obj.__module__.split(".")
        t = t[level * -1:]
        return ".".join(t)

    @staticmethod
    def splitToTuple(s, delimiter):
        return tuple(s.split(delimiter))

    @staticmethod
    def joinLists(lists):
        ret = []
        for tl in lists:
            ret += tl
        return ret

    @staticmethod
    def is_int(s):
        try:
            int(s)
            return True
        except Exception:
            return False

    @staticmethod
    def forceDelete(filename):
        if os.path.islink(filename):
            os.remove(filename)
        elif os.path.isfile(filename):
            os.remove(filename)
        elif os.path.isdir(filename):
            shutil.rmtree(filename)

    @staticmethod
    def mkDirAndClear(dirname):
        EwUtil.forceDelete(dirname)
        os.mkdir(dirname)

    @staticmethod
    def getLineWithoutBlankAndComment(line):
        if line.find("#") >= 0:
            line = line[:line.find("#")]
        line = line.strip()
        return line if line != "" else None

    @staticmethod
    def getFreeSocketPort(portType):
        if portType == "tcp":
            stlist = [socket.SOCK_STREAM]
        elif portType == "udp":
            stlist = [socket.SOCK_DGRAM]
        elif portType == "tcp+udp":
            stlist = [socket.SOCK_STREAM, socket.SOCK_DGRAM]
        else:
            assert False

        for port in range(10000, 65536):
            bFound = True
            for sType in stlist:
                s = socket.socket(socket.AF_INET, sType)
                try:
                    s.bind((('', port)))
                except socket.error:
                    bFound = False
                finally:
                    s.close()
            if bFound:
                return port

        raise Exception("no valid port")

    @staticmethod
    def waitSocketPortForProc(portType, ip, port, proc, timeout=10):
        assert portType in ["tcp", "udp"]
        for i in range(0, timeout*10):
            if proc.poll() is not None:
                raise Exception("process terminated")
            time.sleep(0.1)
            for c in psutil.net_connections(kind=portType):
                # if c.pid == proc.pid and c.status == "LISTEN":        # FIXME: for apache, c.pid is wrong, result of netstat is right
                if c.status == "LISTEN":
                    if c.family == socket.AF_INET and c.laddr[0] == ip and c.laddr[1] == port:
                        return
                    if ip == "0.0.0.0" and c.family == socket.AF_INET6 and c.laddr[0] == "::" and c.laddr[1] == port:
                        return
        raise Exception("timeout")

    @staticmethod
    def touchFile(filename):
        if not os.path.exists(filename):
            with open(filename, 'w'):
                pass

    @staticmethod
    def getSyscallNumber(syscallName):
        # syscallName example: "SYS_prctl"
        out = EwUtil.cmdCallWithInput("/usr/bin/gcc", "#include <sys/syscall.h>\n%s" % (syscallName), "-E", "-")
        syscall_number = out.split("\n")[-1]
        try:
            syscall_number = int(syscall_number)
        except ValueError:
            raise Exception("failed to get syscall number for %s" % (syscallName))
        if not 0 <= syscall_number <= 999:
            raise Exception("failed to get syscall number for %s" % (syscallName))
        return syscall_number


class StdoutRedirector:

    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()


class DynObject:
    # an object that can contain abitrary dynamically created properties and methods
    pass


class DictObject:

    def __init__(self, in_dict):
        for key, val in in_dict.items():
            if isinstance(val, (list, tuple)):
                setattr(self, key, [DictObject(x) if isinstance(x, dict) else x for x in val])
            else:
                setattr(self, key, DictObject(val) if isinstance(val, dict) else val)


class UnixDomainSocketApiServer:

    def __init__(self, serverFile, clientAppearFunc, clientDisappearFunc, notifyFunc):
        # Parameter clientAppearFunc is called after client appears.
        # Parameter clientDisappearFunc is called after we find client disappears and before we destroy the client object.
        # Parameter clientDisappearFunc can be None.

        assert serverFile is not None
        assert clientAppearFunc is not None and notifyFunc is not None

        self.clientAppearFunc = clientAppearFunc
        self.clientDisappearFunc = clientDisappearFunc
        self.notifyFunc = notifyFunc

        self.serverSock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.serverSock.bind(serverFile)
        self.serverSock.listen(5)
        self.serverSourceId = GLib.io_add_watch(self.serverSock, GLib.IO_IN, self.onServerAccept)

        self.clientInfoDict = dict()

    def dispose(self):
        for sock, obj in self.clientInfoDict.items():
            GLib.source_remove(obj.inWatch)
            sock.close()
        GLib.source_remove(self.serverSourceId)
        self.serverSock.close()

    def onServerAccept(self, source, cb_condition):
        # event callback, no exception is allowed

        new_sock, addr = source.accept()

        try:
            data = self.clientAppearFunc(new_sock)
        except Exception:
            # absorb exception raised by upper layer function
            traceback.print_exc()
            new_sock.close()
            return True

        obj = DynObject()
        obj.inWatch = GLib.io_add_watch(new_sock, GLib.IO_IN | GLib.IO_PRI | GLib.IO_ERR | GLib.IO_HUP | GLib.IO_NVAL, self.onRecv)
        obj.recvBuf = b''
        obj.clientData = data
        self.clientInfoDict[new_sock] = obj
        return True

    def onRecv(self, source, cb_condition):
        bCloseSocket = False
        try:
            obj = self.clientInfoDict[source]

            # receive and parse
            obj.recvBuf += source.recv(4096)
            while True:
                i = obj.recvBuf.find(b'\n')
                if i < 0:
                    break
                jsonObj = json.loads(obj.recvBuf[:i].decode("utf-8"))
                obj.recvBuf = obj.recvBuf[i + 1:]
                try:
                    self.notifyFunc(obj.clientData, jsonObj)
                except Exception:
                    # absorb exception raised by upper layer function, FIXME
                    print("upper layer exception")
                    traceback.print_exc()
                    raise

            # remote closed
            if (cb_condition & GLib.IO_HUP):
                bCloseSocket = True
                if len(obj.recvBuf) > 0:
                    raise Exception("remote close")
        except Exception:
            print("excp IO_IN, %d" % (cb_condition & GLib.IO_IN))               # FIXME
            print("excp IO_PRI, %d" % (cb_condition & GLib.IO_PRI))
            print("excp IO_ERR, %d" % (cb_condition & GLib.IO_ERR))
            print("excp IO_HUP, %d" % (cb_condition & GLib.IO_HUP))
            print("excp IO_NVAL, %d" % (cb_condition & GLib.IO_NVAL))
            traceback.print_exc()
        finally:
            if bCloseSocket:
                if self.clientDisappearFunc is not None:
                    self.clientDisappearFunc(self.clientInfoDict[source].clientData)
                del self.clientInfoDict[source]
                source.close()
                return False
            else:
                return True


