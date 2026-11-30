#!/bin/sh
# 載入共用函式。
. ./function.sh
echo "套件安裝目錄：${PKG_PATH}"

check_inst_right
read -p "警告：此操作將移除安裝內容。按 Ctrl+C 取消，或按 Enter 繼續。" readEnterKey
case $1 in
	'bin')
		echo "正在清除伺服器執行檔。"
		rm -rf "${PKG_PATH:?}"/bin/*
		echo "伺服器執行檔已刪除。"
	;;
	'all')
		echo "正在完整解除安裝。"
		rm -rf "${PKG_PATH:?}"
		rm -rf "/usr/bin/${PKG:?}"
		echo "已完成解除安裝。"
	;;
	*)
		echo "用法：請指定目標 './uninstall { all | bin }'。"
esac
