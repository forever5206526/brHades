// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "char_cnslif.hpp"

#include <cstdlib>
#include <cstring>

#include <common/cli.hpp>
#include <common/ers.hpp>
#include <common/showmsg.hpp>
#include <common/socket.hpp>
#include <common/timer.hpp>

#include "char.hpp"

/*======================================================
 * 角色伺服器說明畫面
 *------------------------------------------------------*/
void display_helpscreen(bool do_exit)
{
	ShowInfo("用法：%s [選項]\\n", SERVER_NAME);
	ShowInfo("\\n");
	ShowInfo("選項：\\n");
	ShowInfo(" -?, -h [--help]\\t\\t顯示此說明畫面。\\n");
	ShowInfo(" -v [--version]\\t\\t顯示伺服器版本。\\n");
	ShowInfo(" --run-once\\t\\t\\t載入完成後關閉伺服器（測試用途）。\\n");
	ShowInfo(" --char-config <檔案>\\t\\t使用替代的角色伺服器設定檔。\\n");
	ShowInfo(" --lan-config <檔案>\\t\\t使用替代的 LAN 設定檔。\\n");
	ShowInfo(" --inter-config <檔案>\\t\\t使用替代的伺服器間通訊設定檔。\\n");
	ShowInfo(" --msg-config <檔案>\\t\\t使用替代的訊息設定檔。\\n");
	if( do_exit )
		exit(EXIT_SUCCESS);
}

/**
 * 計時器函式：檢查主控台是否有新的輸入事件。
 * @param tid：計時器 ID。
 * @param tick：執行時的 tick 值。
 * @param id：使用者帳號 ID。
 * @param data：未使用。
 * @return 0。
 */
TIMER_FUNC(cnslif_console_timer){
	char buf[MAX_CONSOLE_IN]; //目前指令最大長度為 63+63+63+3+3

	memset(buf,0,MAX_CONSOLE_IN); //清空輸入緩衝區

	if(cli_hasevent()){
		if(fgets(buf, MAX_CONSOLE_IN, stdin)==nullptr)
			return -1;
		else if(strlen(buf)>MIN_CONSOLE_IN)
			cnslif_parse(buf);
	}
	return 0;
}

// 主控台指令解析器 [Wizputer]
int32 cnslif_parse(const char* buf)
{
	char type[64];
	char command[64];
	int32 n=0;

	if( ( n = sscanf(buf, "%63[^:]:%63[^\\n]", type, command) ) < 2 ){
		if((n = sscanf(buf, "%63[^\\n]", type))<1) return -1; //沒有可處理的參數
	}
	if( n != 2 ){ //輸入字串結束
		ShowNotice("類型：'%s'\\n",type);
		command[0] = '\\0';
	}
	else
		ShowNotice("指令類型：'%s'；指令：'%s'\\n",type,command);

	if( n == 2 && strcmpi("server", type) == 0 ){
		if( strcmpi("shutdown", command) == 0 || strcmpi("exit", command) == 0 || strcmpi("quit", command) == 0 ){
			global_core->signal_shutdown();
		}
		else if( strcmpi("alive", command) == 0 || strcmpi("status", command) == 0 )
			ShowInfo(CL_CYAN "主控台：" CL_BOLD "伺服器運作中。" CL_RESET "\\n");
		else if( strcmpi("reloadconf", command) == 0 ) {
			ShowInfo("正在重新載入設定檔 \\"%s\\"\\n", CHAR_CONF_NAME);
			char_config_read(CHAR_CONF_NAME, false);
		}
	}
	else if( strcmpi("ers_report", type) == 0 ){
		ers_report();
	}
	else if( strcmpi("help", type) == 0 ){
		ShowInfo("可用指令：\\n");
		ShowInfo("\\t server:shutdown => 停止伺服器。\\n");
		ShowInfo("\\t server:alive => 檢查伺服器是否正在運作。\\n");
		ShowInfo("\\t server:reloadconf => 重新載入設定檔：\\"%s\\"\\n", CHAR_CONF_NAME);
		ShowInfo("\\t ers_report => 顯示記憶體資料庫使用情況。\\n");
	}

	return 0;
}

void do_init_chcnslif(void){
	if( charserv_config.console ){ //開始監聽主控台輸入
		add_timer_func_list(cnslif_console_timer, "cnslif_console_timer");
		add_timer_interval(gettick()+1000, cnslif_console_timer, 0, 0, 1000); //每秒執行一次，首次於 1 秒後執行
	}
}
