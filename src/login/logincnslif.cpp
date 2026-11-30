// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "logincnslif.hpp"

#include <cstdlib>
#include <cstring>

#include <common/cli.hpp>
#include <common/md5calc.hpp>
#include <common/mmo.hpp> //cbasetype + NAME_LENGTH
#include <common/showmsg.hpp> //show notice
#include <common/strlib.hpp>
#include <common/timer.hpp>

#include "login.hpp"

/**
 * 登入伺服器主控台說明畫面：啟動選項資訊。
 * 請勿重新命名此處供 extern 使用的函式。
 * @param do_exit：是否結束程式執行。
 */
void display_helpscreen(bool do_exit) {
	ShowInfo("用法：%s [選項]\n", SERVER_NAME);
	ShowInfo("\n");
	ShowInfo("選項：\n");
	ShowInfo("  -?, -h [--help]\t\t顯示此說明畫面。\n");
	ShowInfo("  -v [--version]\t\t顯示伺服器版本。\n");
	ShowInfo("  --run-once\t\t\t載入完成後關閉伺服器（測試用途）。\n");
	ShowInfo("  --login-config <檔案>\t\t使用替代的登入伺服器設定檔。\n");
	ShowInfo("  --lan-config <檔案>\t\t使用替代的 LAN 設定檔。\n");
	ShowInfo("  --msg-config <檔案>\t\t使用替代的訊息設定檔。\n");
	if( do_exit )
		exit(EXIT_SUCCESS);
}

/**
 * 主控台指令解析器。
 * 指令由 cli.cpp 傳入。
 * 所有伺服器共用此函式名稱，且由 cli 中的 extern 宣告使用，請勿重新命名。
 * @author [Wizputer]
 * @param buf：待解析的主控台輸入內容。
 * @return 1 代表成功。
 */
int32 cnslif_parse(const char* buf){
	char type[64];
	char command[64];
	int32 n=0;

	if( ( n = sscanf(buf, "%127[^:]:%255[^\\n\\r]", type, command) ) < 2 ){
		if((n = sscanf(buf, "%63[^\\n]", type))<1) return -1; //沒有可處理的參數
	}
	if( n != 2 ){ //輸入字串結束
		ShowNotice("類型：'%s'\\n",type);
		command[0] = '\\0';
	}
	else
		ShowNotice("指令類型：'%s'；指令：'%s'\\n",type,command);

	if( n == 2 ){
		if(strcmpi("server", type) == 0 ){
			if( strcmpi("shutdown", command) == 0 || strcmpi("exit", command) == 0 || strcmpi("quit", command) == 0 ){
				global_core->signal_shutdown();
			}
			else if( strcmpi("alive", command) == 0 || strcmpi("status", command) == 0 )
				ShowInfo(CL_CYAN "主控台：" CL_BOLD "伺服器運作中。" CL_RESET"\\n");
			else if( strcmpi("reloadconf", command) == 0 ) {
				ShowInfo("正在重新載入設定檔 \\"%s\\"\\n", LOGIN_CONF_NAME);
				login_config_read(LOGIN_CONF_NAME, false);
			}
		}
		if( strcmpi("create",type) == 0 )
		{
			char username[NAME_LENGTH], password[NAME_LENGTH], md5password[32+1], sex; //23+1 plaintext 32+1 md5
			bool md5 = 0;
			if( sscanf(command, "%23s %23s %c", username, password, &sex) < 3 || strnlen(username, sizeof(username)) < 4 || strnlen(password, sizeof(password)) < 1 ){
				ShowWarning("主控台：'%s' 的參數無效。用法：%s <使用者名稱> <密碼> <性別:F/M>\\n", type, type);
				return 0;
			}
			if( login_config.use_md5_passwds ){
				MD5_String(password,md5password);
				md5 = 1;
			}
			if( login_mmo_auth_new(username,(md5?md5password:password), TOUPPER(sex), "0.0.0.0") != -1 ){
				ShowError("主控台：建立帳號失敗。\\n");
				return 0;
			}
			ShowStatus("主控台：帳號 '%s' 已成功建立。\\n", username);
		}
	}
	else if( strcmpi("help", type) == 0 ){
		ShowInfo("可用指令：\\n");
		ShowInfo("\\t server:shutdown => 停止伺服器。\\n");
		ShowInfo("\\t server:alive => 檢查伺服器是否正在運作。\\n");
		ShowInfo("\\t server:reloadconf => 重新載入設定檔：\\"%s\\"\\n", LOGIN_CONF_NAME);
		ShowInfo("\\t create:<使用者名稱> <密碼> <性別:M|F> => 建立新帳號。\\n");
	}
	return 1;
}

/**
 * 初始化模組。
 * 登入伺服器啟動時呼叫；可在此建立資料庫或其他長生命週期變數。
 */
void do_init_logincnslif(void){
	if( login_config.console ) {
		add_timer_func_list(parse_console_timer, "parse_console_timer");
		add_timer_interval(gettick()+1000, parse_console_timer, 0, 0, 1000); //每秒執行一次，首次於 1 秒後執行
	}
}

/**
 * 清理模組；登入伺服器停止時呼叫。
 */
void do_final_logincnslif(void){
	return;
}
