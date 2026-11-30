#!/bin/sh
# 載入共用函式。
. ./function.sh

#read -p "警告：此安裝程式仍屬實驗性功能。按 Ctrl+C 取消，或按 Enter 繼續。" readEnterKey

# 注意：此程序需要 GNU getopt。在 Mac OS X 與 FreeBSD 上，必須另外安裝；
# 詳細資訊請參閱下方說明。
TEMP=$(getopt -o d: -l destdir: -- "$@")
if [ $? != 0 ] ; then echo "參數解析失敗，安裝程序已終止。" >&2 ; exit 1 ; fi
# TEMP 外層的引號不可省略，否則參數內容可能遭到錯誤拆分。
eval set -- "${TEMP}"

eval set -- "${TEMP}"
while [ $# -gt 0 ]
do
    case "$1" in
    (-d | --destdir) PKG_PATH="$2"; shift;;
    esac
    shift
done

echo "安裝目標目錄：${PKG_PATH}"
check_inst_right
check_files
mkdir -p "${PKG_PATH}/bin/"
mkdir -p "${PKG_PATH}/etc/${PKG}/"
mkdir -p "${PKG_PATH}/usr/${PKG}/"
mkdir -p "${PKG_PATH}/var/${PKG}/log"

# 將所有檔案複製到 opt/ 目錄，並依一般 Unix 目錄階層配置。
cp -r db/ "${PKG_PATH}/var/${PKG}/db"
if [ -d log ]; then cp -r log/* "${PKG_PATH}/var/${PKG}/log/"; fi
cp -r conf/ "${PKG_PATH}/etc/${PKG}/conf"
cp -r npc/ "${PKG_PATH}/usr/${PKG}/npc"
cp athena-start "${PKG_PATH}/"
cp *-server* "${PKG_PATH}/bin/"

ln -fs "${PKG_PATH}/var/${PKG}/db/" "${PKG_PATH}/db"
ln -fs "${PKG_PATH}/var/${PKG}/log/" "${PKG_PATH}/log"
ln -fs "${PKG_PATH}/etc/${PKG}/conf/" "${PKG_PATH}/conf"
ln -fs "${PKG_PATH}/usr/${PKG}/npc/" "${PKG_PATH}/npc"
ln -fs "${PKG_PATH}/athena-start" "/usr/bin/${PKG}"
for f in $(ls "${PKG_PATH}/bin/") ; do ln -fs "${PKG_PATH}/bin/${f}" "${PKG_PATH}/${f}"; done
echo "安裝完成。現在可使用 '${PKG} start' 指令管理伺服器。"
