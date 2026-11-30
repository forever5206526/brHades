L_SRV=login-server
C_SRV=char-server
M_SRV=map-server
W_SRV=web-server
INST_PATH=/opt
PKG=rathena
PKG_PATH="${INST_PATH}/${PKG}"

check_files() {
    for i in ${L_SRV} ${C_SRV} ${M_SRV} ${W_SRV}
    do
        if [ ! -f ./$i ]; then
            echo "找不到伺服器執行檔：$i。安裝程序即將結束。"
            exit 1;
        fi
    done
}

check_inst_right(){
    if [ ! -w "${INST_PATH}" ]; then echo "需要 sudo 權限才能執行安裝程序（必須具備 ${INST_PATH}/ 的讀取與寫入權限）。" && exit; fi
}

inst_launch_workaround(){
  if [ -d "${PKG_PATH}" ]; then
    if [ "$(pwd)" != "${PKG_PATH}" ]; then cd "${PKG_PATH}"; fi
  fi
}
