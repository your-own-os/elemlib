#!/usr/bin/python3
# -*- coding: utf-8; tab-width: 4; indent-tabs-mode: t -*-

import os
import pwd
import grp


class EwConst:

    etcDir = "/etc/elemwh"
    libDir = "/usr/lib64/elemwh"
    elementDir = os.path.join(libDir, "element")
    providerDir = os.path.join(libDir, "provider")

    dataDir = "/var/lib/mirrors"
    cacheDir = "/var/cache/mirrors"
    logDir = "/var/log/mirrors"
    runDir = "/run/mirrors"
    tmpDir = "/tmp/mirrors"             # FIXME

    rotateLogFileSize = 10 * 1024 * 1024
    rotateLogFileCount = 2

    user = "mirrors"
    group = "mirrors"
    uid = pwd.getpwnam(user).pw_uid
    gid = grp.getgrnam(group).gr_gid

    mainCfgFile = os.path.join(etcDir, "main.conf")
    pluginCfgFileGlobPattern = os.path.join(etcDir, "plugin-*.conf")
    pidFile = os.path.join(runDir, "mirrors.pid")
    updaterApiSocket = os.path.join(runDir, "updater.socket")
    factoryApiSocket = os.path.join(runDir, "factory.socket")

    avahiSupport = True
    avahiServiceName = "_mirrors._tcp"

    pserversSupport = True


class EwParam:

    def __init__(self):
        self.listenIp = "0.0.0.0"
        self.mainPort = 2300

        self.mainCfg = {
            "preferedUpdatePeriodList": [],     # { "start": CRON-EXPRESSION, "time": HOURS }
            "country": "CN",
            "location": "",
            "pserver-domain-name": None,
        }

        self.mainloop = None

        # global data manager and objects
        self.globalDataManager = None
        self.mirrorSiteDict = dict()
        self.mirrorSiteFactoryDict = dict()
        self.storageDict = dict()
        self.advertiserDict = dict()

        # business objects
        self.globalAdvertiser = None
        self.factoryRunner = None
        self.updater = None
        self.avahiObj = None
        self.pserversClientObj = None
