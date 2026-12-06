// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "web.hpp"

#include <chrono>
#include <cstdlib>
#include <cstring>
#include <string>
#include <filesystem>
#include <thread>
#include <sstream>

#include <common/cli.hpp>
#include <common/encoding.hpp>
#include <common/core.hpp>
#include <common/malloc.hpp>
#include <common/md5calc.hpp>
#include <common/mmo.hpp>
#include <common/msg_conf.hpp>
#include <common/random.hpp>
#include <common/showmsg.hpp>
#include <common/socket.hpp> //ip2str
#include <common/sql.hpp>
#include <common/strlib.hpp>
#include <common/timer.hpp>
#include <common/utilities.hpp>
#include <common/utils.hpp>
#include <config/core.hpp>

#include "charconfig_controller.hpp"
#include "emblem_controller.hpp"
#include "http.hpp"
#include "merchantstore_controller.hpp"
#include "partybooking_controller.hpp"
#include "userconfig_controller.hpp"


using namespace brhades;
using namespace brhades::server_core;
using namespace brhades::server_web;

#define WEB_MAX_MSG 30				/// Max number predefined in msg_conf
static char* msg_table[WEB_MAX_MSG];	/// Web Server messages_conf

struct Web_Config web_config {};
struct Inter_Config inter_config {};
std::shared_ptr<httplib::Server> http_server;

std::string login_server_ip = "127.0.0.1";
uint16 login_server_port = 3306;
std::string login_server_id = "ragnarok";
std::string login_server_pw = "";
std::string login_server_db = "ragnarok";

std::string char_server_ip = "127.0.0.1";
uint16  char_server_port = 3306;
std::string char_server_id = "ragnarok";
std::string char_server_pw = "";
std::string char_server_db = "ragnarok";

std::string map_server_ip = "127.0.0.1";
uint16 map_server_port = 3306;
std::string map_server_id = "ragnarok";
std::string map_server_pw = "";
std::string map_server_db = "ragnarok";

std::string web_server_ip = "127.0.0.1";
uint16 web_server_port = 3306;
std::string web_server_id = "ragnarok";
std::string web_server_pw = "";
std::string web_server_db = "ragnarok";

Sql * login_handle = nullptr;
Sql * char_handle = nullptr;
Sql * map_handle = nullptr;
Sql * web_handle = nullptr;

char login_table[256] = "login";
char guild_emblems_table[256] = "guild_emblems";
char user_configs_table[256] = "user_configs";
char char_configs_table[256] = "char_configs";
char merchant_configs_table[256] = "merchant_configs";
char party_table[256] = "party";
char partybookings_table[256] = "party_bookings";
char guild_db_table[256] = "guild";
char char_db_table[256] = "char";

static bool web_table_name_to_utf8(char* destination, size_t destination_size, const char* source) {
	std::string utf8;
	if (!hadepanda_codepage_to_utf8(source, 0, utf8) || utf8.size() >= destination_size) {
		ShowError("網頁 SQL 資料表名稱無法轉換為 UTF-8 或超過緩衝區容量。\n");
		return false;
	}
	safestrncpy(destination, utf8.c_str(), destination_size);
	return true;
}

int32 parse_console(const char * buf) {
	return 1;
}

std::thread svr_thr;

/// Msg_conf tayloring
int32 web_msg_config_read(char *cfgName){
	return _msg_config_read(cfgName,WEB_MAX_MSG,msg_table);
}
const char* web_msg_txt(int32 msg_number){
	return _msg_txt(msg_number,WEB_MAX_MSG,msg_table);
}
void web_do_final_msg(void){
	_do_final_msg(WEB_MAX_MSG,msg_table);
}
/// Set and read Configurations

/**
 * Reading main configuration file.
 * @param cfgName: Name of the configuration (could be fullpath)
 * @param normal: Config read normally when server started
 * @return True:success, Fals:failure (file not found|readable)
 */
bool web_config_read(const char* cfgName, bool normal) {
	char line[1024], w1[32], w2[1024];
	std::string fileText;
	if (!hadepanda_read_text_file(cfgName, fileText)) {
		ShowError("無法讀取或辨識設定檔（%s）。\n", cfgName);
		return false;
	}
	std::istringstream stream(fileText);
	std::string rawLine;
	while (std::getline(stream, rawLine)) {
		if (rawLine.size() >= sizeof(line)) {
			ShowWarning("Web 設定檔 %s 存在過長的資料行，已略過。\n", cfgName);
			continue;
		}
		safestrncpy(line, rawLine.c_str(), sizeof(line));
		if (line[0] == '/' && line[1] == '/')
			continue;
		
		if (sscanf(line, "%31[^:]: %1023[^\r\n]", w1, w2) < 2)
			continue;
		
		// Config that loaded only when server started, not by reloading config file
		if (normal) {
			if (!strcmpi(w1, "bind_ip")) {
				web_config.web_ip = w2;
			} else if (!strcmpi(w1, "web_port"))
				web_config.web_port = (uint16)atoi(w2);
		}

		if (!strcmpi(w1, "timestamp_format"))
			safestrncpy(timestamp_format, w2, 20);
		else if (!strcmpi(w1, "db_path"))
			safestrncpy(db_path, w2, ARRAYLENGTH(db_path));
		else if (!strcmpi(w1, "stdout_with_ansisequence"))
			stdout_with_ansisequence = config_switch(w2);
		else if (!strcmpi(w1, "console_silent")) {
			msg_silent = atoi(w2);
			if (msg_silent) /* only bother if we have actually this enabled */
				ShowInfo("主控台靜音設定：%d。\n", msg_silent);
		}
		else if (!strcmpi(w1, "console_msg_log"))
			console_msg_log = atoi(w2);
		else if (!strcmpi(w1, "console_log_filepath"))
			safestrncpy(console_log_filepath, w2, sizeof(console_log_filepath));
		else if (!strcmpi(w1, "print_req_res"))
			web_config.print_req_res = config_switch(w2);
		else if (!strcmpi(w1, "import")) {
			if (std::filesystem::exists(w2)) {
				web_config_read(w2, normal);
			} else {
				ShowError("設定檔中的路徑無效：%s。\n", w2);
			}
		}
		else if (!strcmpi(w1, "allow_gifs"))
			web_config.allow_gifs = config_switch(w2) == 1;
	}
	ShowInfo("已完成讀取設定檔：%s。\n", cfgName);
	return true;
}

/*==========================================
 * read config file
 *------------------------------------------*/
int32 inter_config_read(const char* cfgName)
{
	char line[1024];
	std::string fileText;
	if (!hadepanda_read_text_file(cfgName, fileText)) {
		ShowError("無法讀取或辨識設定檔：%s。\n", cfgName);
		return 1;
	}
	std::istringstream stream(fileText);
	std::string rawLine;
	while (std::getline(stream, rawLine)) {
		if (rawLine.size() >= sizeof(line)) {
			ShowWarning("Web SQL 設定檔 %s 存在過長的資料行，已略過。\n", cfgName);
			continue;
		}
		safestrncpy(line, rawLine.c_str(), sizeof(line));
		char w1[24], w2[1024];

		if (line[0] == '/' && line[1] == '/')
			continue;

		if (sscanf(line, "%23[^:]: %1023[^\r\n]", w1, w2) != 2)
			continue;

		if (!strcmpi(w1, "sql_db_id")) { login_server_id = char_server_id = map_server_id = web_server_id = w2; }
        else if (!strcmpi(w1, "sql_db_pw")) { login_server_pw = char_server_pw = map_server_pw = web_server_pw = w2; }
        else if (!strcmpi(w1, "sql_db_db")) { login_server_db = char_server_db = map_server_db = web_server_db = w2; }
        else if (!strcmpi(w1, "sql_db_ip")) { login_server_ip = char_server_ip = map_server_ip = web_server_ip = w2; }
        else if (!strcmpi(w1, "sql_db_port")) { login_server_port = char_server_port = map_server_port = web_server_port = (uint16)strtoul(w2, nullptr, 10); }
        else if (!strcmpi(w1, "emblem_transparency_limit"))
			inter_config.emblem_woe_change = atoi(w2);
		else if (!strcmpi(w1, "emblem_transparency_limit"))
			inter_config.emblem_woe_change = config_switch(w2) == 1;
		else if(!strcmpi(w1,"login_server_ip"))
			login_server_ip = w2;
		else if(!strcmpi(w1,"login_server_port"))
			login_server_port = (uint16)strtoul( w2, nullptr, 10 );
		else if(!strcmpi(w1,"login_server_id"))
			login_server_id = w2;
		else if(!strcmpi(w1,"login_server_pw"))
			login_server_pw = w2;
		else if(!strcmpi(w1,"login_server_db"))
			login_server_db = w2;
		else if(!strcmpi(w1,"char_server_ip"))
			char_server_ip = w2;
		else if(!strcmpi(w1,"char_server_port"))
			char_server_port = (uint16)strtoul( w2, nullptr, 10 );
		else if(!strcmpi(w1,"char_server_id"))
			char_server_id = w2;
		else if(!strcmpi(w1,"char_server_pw"))
			char_server_pw = w2;
		else if(!strcmpi(w1,"char_server_db"))
			char_server_db = w2;
		else if(!strcmpi(w1,"map_server_ip"))
			map_server_ip = w2;
		else if(!strcmpi(w1,"map_server_port"))
			map_server_port = (uint16)strtoul( w2, nullptr, 10 );
		else if(!strcmpi(w1,"map_server_id"))
			map_server_id = w2;
		else if(!strcmpi(w1,"map_server_pw"))
			map_server_pw = w2;
		else if(!strcmpi(w1,"map_server_db"))
			map_server_db = w2;
		else if(!strcmpi(w1,"web_server_ip"))
			web_server_ip = w2;
		else if(!strcmpi(w1,"web_server_port"))
			web_server_port = (uint16)strtoul( w2, nullptr, 10 );
		else if(!strcmpi(w1,"web_server_id"))
			web_server_id = w2;
		else if(!strcmpi(w1,"web_server_pw"))
			web_server_pw = w2;
		else if(!strcmpi(w1,"web_server_db"))
			web_server_db = w2;
		else if (!strcmpi(w1, "user_configs")) {
			if (!web_table_name_to_utf8(user_configs_table, sizeof(user_configs_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "char_configs")) {
			if (!web_table_name_to_utf8(char_configs_table, sizeof(char_configs_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "merchant_configs")) {
			if (!web_table_name_to_utf8(merchant_configs_table, sizeof(merchant_configs_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "party_db")) {
			if (!web_table_name_to_utf8(party_table, sizeof(party_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "partybookings_table")) {
			if (!web_table_name_to_utf8(partybookings_table, sizeof(partybookings_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "guild_emblems")) {
			if (!web_table_name_to_utf8(guild_emblems_table, sizeof(guild_emblems_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "login_server_account_db")) {
			if (!web_table_name_to_utf8(login_table, sizeof(login_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "guild_db")) {
			if (!web_table_name_to_utf8(guild_db_table, sizeof(guild_db_table), w2)) return 1;
		}
		else if (!strcmpi(w1, "char_db")) {
			if (!web_table_name_to_utf8(char_db_table, sizeof(char_db_table), w2)) return 1;
		}
		else if(!strcmpi(w1,"import")){
			if (std::filesystem::exists(w2)) {
				inter_config_read(w2);
			} else {
				ShowError("設定檔中的路徑無效：%s。\n", w2);
			}
		}	
	}
	ShowInfo ("已完成讀取設定檔：%s。\n", cfgName);

	return 0;
}


void web_set_defaults() {
	web_config.web_ip = "0.0.0.0";
	web_config.web_port = 8888;
	safestrncpy(web_config.webconf_name, "conf/web_athena.conf", sizeof(web_config.webconf_name));
	safestrncpy(web_config.msgconf_name, "conf/msg_conf/web_msg.conf", sizeof(web_config.msgconf_name));
	web_config.print_req_res = false;

	inter_config.emblem_transparency_limit = 100;
	inter_config.emblem_woe_change = true;
}


/// Constructor destructor and signal handlers

int32 web_sql_init(void) {
	// login db connection
	login_handle = Sql_Malloc();
	ShowInfo("正在連線至登入資料庫……\n");

	if (SQL_ERROR == Sql_Connect(login_handle, login_server_id.c_str(), login_server_pw.c_str(), login_server_ip.c_str(), login_server_port, login_server_db.c_str(), true)) {
		ShowError("無法連線至資料庫（使用者：'%s'，主機：'%s'，連接埠：'%hu'，資料庫：'%s'）。\n",
			login_server_id.c_str(), login_server_ip.c_str(), login_server_port, login_server_db.c_str());
		Sql_ShowDebug(login_handle);
		Sql_Free(login_handle);
		exit(EXIT_FAILURE);
	}
	ShowStatus("登入伺服器資料庫連線成功！\n");

	char_handle = Sql_Malloc();
	ShowInfo("正在連線至角色資料庫……\n");

	if (SQL_ERROR == Sql_Connect(char_handle, char_server_id.c_str(), char_server_pw.c_str(), char_server_ip.c_str(), char_server_port, char_server_db.c_str(), true)) {
		ShowError("無法連線至資料庫（使用者：'%s'，主機：'%s'，連接埠：'%hu'，資料庫：'%s'）。\n",
			char_server_id.c_str(), char_server_ip.c_str(), char_server_port, char_server_db.c_str());
		Sql_ShowDebug(char_handle);
		Sql_Free(char_handle);
		exit(EXIT_FAILURE);
	}
	ShowStatus("角色伺服器資料庫連線成功！\n");

	map_handle = Sql_Malloc();
	ShowInfo("正在連線至地圖資料庫……\n");

	if (SQL_ERROR == Sql_Connect(map_handle, map_server_id.c_str(), map_server_pw.c_str(), map_server_ip.c_str(), map_server_port, map_server_db.c_str(), true)) {
		ShowError("無法連線至資料庫（使用者：'%s'，主機：'%s'，連接埠：'%hu'，資料庫：'%s'）。\n",
			map_server_id.c_str(), map_server_ip.c_str(), map_server_port, map_server_db.c_str());
		Sql_ShowDebug(map_handle);
		Sql_Free(map_handle);
		exit(EXIT_FAILURE);
	}
	ShowStatus("地圖伺服器資料庫連線成功！\n");

	web_handle = Sql_Malloc();
	ShowInfo("正在連線至網頁伺服器資料庫……\n");

	if (SQL_ERROR == Sql_Connect(web_handle, web_server_id.c_str(), web_server_pw.c_str(), web_server_ip.c_str(), web_server_port, web_server_db.c_str(), true)) {
		ShowError("無法連線至資料庫（使用者：'%s'，主機：'%s'，連接埠：'%hu'，資料庫：'%s'）。\n",
			web_server_id.c_str(), web_server_ip.c_str(), web_server_port, web_server_db.c_str());
		Sql_ShowDebug(web_handle);
		Sql_Free(web_handle);
		exit(EXIT_FAILURE);
	}
	ShowStatus("網頁伺服器資料庫連線成功！\n");

	return 0;
}

int32 web_sql_close(void)
{
	ShowStatus("正在關閉登入資料庫連線……\n");
	Sql_Free(login_handle);
	login_handle = nullptr;
	ShowStatus("正在關閉角色資料庫連線……\n");
	Sql_Free(char_handle);
	char_handle = nullptr;
	ShowStatus("正在關閉地圖資料庫連線……\n");
	Sql_Free(map_handle);
	map_handle = nullptr;
	ShowStatus("正在關閉網頁伺服器資料庫連線……\n");
	Sql_Free(web_handle);
	web_handle = nullptr;

	return 0;
}

/**
 * web-server destructor
 *  dealloc..., function called at exit of the web-server
 */
void WebServer::finalize(){
	ShowStatus("正在結束……\n");
#ifdef WEB_SERVER_ENABLE
	http_server->stop();
	svr_thr.join();
	web_sql_close();
#endif
	do_final_msg();
	ShowStatus("已結束。\n");
}

/**
 * Signal handler
 *  Function called when the server has received a crash signal.
 *  current signal catch : SIGSEGV, SIGFPE
 */
void WebServer::handle_crash(){
#ifdef WEB_SERVER_ENABLE
	http_server->stop();
	svr_thr.join();
#endif
}

/*======================================================
 * Map-Server help options screen
 *------------------------------------------------------*/
void display_helpscreen(bool do_exit)
{
	ShowInfo("用法：%s\n", SERVER_NAME);
	if( do_exit )
		exit(EXIT_SUCCESS);
}

// called just before sending repsonse
void logger(const Request & req, const Response & res) {
	// make this a config
	if (web_config.print_req_res) {
		ShowDebug("Incoming Headers are:\n");
		for (const auto & header : req.headers) {
			ShowDebug("\t%s: %s\n", header.first.c_str(), header.second.c_str());
		}
		ShowDebug("Incoming Pages are:\n");
		for (const auto & file : req.files) {
			ShowDebug("\t%s: %s\n", file.first.c_str(), file.second.content.c_str());
		}
		ShowDebug("Outgoing Headers are:\n");
		for (const auto & header : res.headers) {
			ShowDebug("\t%s: %s\n", header.first.c_str(), header.second.c_str());
		}
		ShowDebug("Response status is: %d\n", res.status);
		// since the body may be binary, might not print entire body (has null character).
		ShowDebug("Body is:\n%s\n", res.body.c_str());
	}
	ShowInfo("%s [%s %s] %d\n", req.remote_addr.c_str(), req.method.c_str(), req.path.c_str(), res.status);
}


bool WebServer::initialize( int32 argc, char* argv[] ){
#ifndef WEB_SERVER_ENABLE
	ShowStatus("網頁伺服器目前正在" CL_GREEN "停止" CL_RESET "（PACKETVER 版本過舊，無法使用）。\n\n");
	this->signal_shutdown();
	return true;
#else
	INTER_CONF_NAME="conf/inter_athena.conf";

	safestrncpy(console_log_filepath, "./log/web-msg_log.log", sizeof(console_log_filepath));

	// read web-server configuration
	web_set_defaults();
	web_config_read(web_config.webconf_name, true);
	msg_config_read(web_config.msgconf_name);

	inter_config_read(INTER_CONF_NAME);
	// end config

	web_sql_init();

	ShowStatus("正在啟動網頁伺服器……\n");

	http_server = std::make_shared<httplib::Server>();
	// set up routes
	http_server->Post("/charconfig/load", charconfig_load);
	http_server->Post("/charconfig/save", charconfig_save);
	http_server->Post("/emblem/download", emblem_download);
	http_server->Post("/emblem/upload", emblem_upload);
	http_server->Post("/MerchantStore/load", merchantstore_load);
	http_server->Post("/MerchantStore/save", merchantstore_save);
	http_server->Post("/party/add", partybooking_add);
	http_server->Post("/party/del", partybooking_delete);
	http_server->Post("/party/get", partybooking_get);
	http_server->Post("/party/info", partybooking_info);
	http_server->Post("/party/list", partybooking_list);
	http_server->Post("/party/search", partybooking_search);
	http_server->Post("/userconfig/load", userconfig_load);
	http_server->Post("/userconfig/save", userconfig_save);

	// set up logger
	http_server->set_logger(logger);

	svr_thr = std::thread([] {
		http_server->listen(web_config.web_ip.c_str(), web_config.web_port);
	});

	for (int32 i = 0; i < 10; i++) {
		if( global_core->get_status() == e_core_status::STOPPING ){
			return true;
		}

		if (http_server->is_running())
			break;
		ShowDebug("Web 伺服器未執行，暫停 1 秒。\n");
		std::this_thread::sleep_for(std::chrono::seconds(1));
	}

	if (!http_server->is_running()) {
		ShowError("網頁伺服器啟動失敗，正在停止。\n");
		return false;
	}

	ShowStatus("網頁伺服器目前" CL_GREEN "已就緒" CL_RESET "（正在監聽連接埠 %u）。\n\n", web_config.web_port);
	return true;
#endif
}

void WebServer::handle_main( t_tick next ){
	std::this_thread::sleep_for( std::chrono::milliseconds( next ) );
}

int32 main( int32 argc, char *argv[] ){
	return main_core<WebServer>( argc, argv );
}
