:::PURPOSE: print working directory
:::USAGE  : pwdd.bat --help
:::LICENSE: MIT License / (C) @sxlderek
:::REQUIRE: python
@echo off
setlocal
set "mode=L"
set "fmt=win"
:parse
if "%~1"=="" goto :run
if /i "%~1"=="--help" goto :help
set "arg=%~1"
if not "%arg:~0,1%"=="-" goto :invalid
set "flags=%arg:~1%"
if "%flags%"=="" goto :invalid
:flags
if "%flags%"=="" (shift& goto :parse)
set "f=%flags:~0,1%"
set "flags=%flags:~1%"
if /i "%f%"=="L" set "mode=L"
if /i "%f%"=="P" set "mode=P"
if /i "%f%"=="X" (set "mode=P"& set "fmt=linux")
if "%f%"=="8" set "fmt=short"
if /i not "%f%"=="L" if /i not "%f%"=="P" if /i not "%f%"=="X" if not "%f%"=="8" goto :invalid
goto :flags

:run
if "%fmt%"=="linux" goto :linux
if "%fmt%"=="short" goto :short
if "%mode%"=="L" goto :logical
python -c "import os,sys; print(os.path.realpath(sys.argv[1]))" "%CD%"
exit /b %errorlevel%

:logical
for %%I in ("%CD%") do echo %%~I
exit /b 0

:linux
python -c "import os,sys,re; p=sys.argv[1]; p=os.path.realpath(p) if sys.argv[2]=='P' else p; p=p.replace('\\','/'); m=re.match(r'^([A-Za-z]):(/.*)?$',p); print('/'+m.group(1).lower()+(m.group(2) or '/') if m else p)" "%CD%" %mode%
exit /b %errorlevel%

:short
if "%mode%"=="P" goto :shortphysical
for %%I in ("%CD%") do echo %%~sI
exit /b 0

:shortphysical
python -c "import ctypes,os,sys; p=os.path.realpath(sys.argv[1]); b=ctypes.create_unicode_buffer(32768); n=ctypes.windll.kernel32.GetShortPathNameW(p,b,len(b)); print(b.value if n else p)" "%CD%"
exit /b %errorlevel%

:invalid
echo pwd: invalid option: %~1 1>&2
echo Try 'pwd --help' for more information. 1>&2
exit /b 1

:help
echo pwd: pwd [-LPX8]
echo     Print the name of the current working directory.
echo.
echo     Options:
echo       -L        print the value of %%CD%% if it names the current working
echo                 directory
echo       -P        print the physical directory, without any symbolic links
echo       -X        print the physical directory in Git Bash (POSIX) format
echo       -8        print the 8.3 short form of the -L/-P path (default -L)
echo.
echo     By default, `pwd' behaves as if `-L' were specified.
exit /b 0
