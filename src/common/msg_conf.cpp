// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#include "msg_conf.hpp"
#include "encoding.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sstream>
#include <string>

#include "malloc.hpp"
#include "showmsg.hpp"
#include "strlib.hpp"

/*
 * Return the message string of the specified number by [Yor]
 * (read in table msg_table, with specified lenght table in size)
 */
const char* _msg_txt(int32 msg_number,int32 size, char ** msg_table)
{
	if (msg_number >= 0 && msg_number < size &&
		msg_table[msg_number] != nullptr && msg_table[msg_number][0] != '\0')
	return msg_table[msg_number];

	return "??";
}


/*
 * Read txt file and store them into msg_table
 */
int32 _msg_config_read(const char* cfgName, int32 size, char** msg_table)
{
	uint16 msg_number, msg_count = 0, line_num = 0;
	char line[1024], w1[8], w2[512];
	static int32 called = 1;

	std::string fileText;
	if (!hadepanda_read_text_file(cfgName, fileText)) {
		ShowError("無法讀取或辨識訊息設定檔：%s\n", cfgName);
		return -1;
	}

	if ((--called) == 0)
		memset(msg_table, 0, sizeof(msg_table[0]) * size);

	std::istringstream stream(fileText);
	std::string rawLine;
	while (std::getline(stream, rawLine)) {
		line_num++;
		if (rawLine.size() >= sizeof(line)) {
			ShowWarning("訊息設定檔 '%s' 第 %d 行超過允許長度，已略過。\n", cfgName, line_num);
			continue;
		}
		safestrncpy(line, rawLine.c_str(), sizeof(line));
		if (line[0] == '/' && line[1] == '/')
			continue;
		if (sscanf(line, "%7[^:]: %511[^\r\n]", w1, w2) != 2)
			continue;

		msg_number = atoi(w1);
		if (msg_number >= 0 && msg_number < size) {
			if (msg_table[msg_number] != nullptr)
				aFree(msg_table[msg_number]);
			size_t len = strnlen(w2, sizeof(w2)) + 1;
			msg_table[msg_number] = (char*)aMalloc(len * sizeof(char));
			safestrncpy(msg_table[msg_number], w2, len);
			msg_count++;
		} else
			ShowWarning("訊息識別碼 '%s' 無效，位於檔案 '%s' 第 %d 行。\n", w1, cfgName, line_num);
	}

	ShowInfo("已讀取 " CL_WHITE "'%d'" CL_RESET " 則訊息，來源：" CL_WHITE " '%s'" CL_RESET "。\n", msg_count, cfgName);
	return 0;
}

/*
 * Destroy msg_table (freeup mem)
 */
void _do_final_msg(int32 size, char ** msg_table){
	int32 i;
	for (i = 0; i < size; i++)
		aFree(msg_table[i]);
}

/*
 * lookup a langtype string into his associate langtype number
 * return -1 if not found
 */
static constexpr std::string_view languages[] = {"eng", "rus", "spn", "grm", "twn", "mal", "idn", "frn", "por", "tha"};
int32 msg_langstr2langtype(std::string_view langtype) {
    
    for (size_t i = 0; i < std::size(languages); i++) {
        if (langtype.substr(0, 3) == languages[i]) {
		return static_cast<int32>(i);
        }
    }
    
    return -1; // Caso não encontre a linguagem
}

/*
 * lookup a langtype into his associate lang string
 * return ?? if not found
 */
const char* msg_langtype2langstr(int32 langtype){
	switch(langtype){
		case 0: return "English (ENG)";
		case 1: return "Russkiy (RUS)"; //transliteration
		case 2: return "Espanol (SPN)";
		case 3: return "Deutsch (GRM)";
		case 4: return "繁體中文（TWN）";
		case 5: return "Bahasa Malaysia (MAL)";
		case 6: return "Bahasa Indonesia (IDN)";
		case 7: return "Francais (FRN)";
		case 8: return "Portugues Brasileiro (POR)";
		case 9: return "Thai (THA)";
		default: return "??";
	}
}

/*
 * verify that the choosen langtype is enable
 * return
 *  1 : langage enable
 * -1 : false range
 * -2 : disable
 */
int32 msg_checklangtype(int32 lang, bool display){
	uint16 test= (1<<(lang-1));
	if(!lang) return 1; //default english
	else if(lang < 0 || test > LANG_MAX) return -1; //false range
	else if (LANG_ENABLE&test) return 1;
	else if(display) {
		ShowDebug("Unsupported langtype '%d'.\n",lang);
	}
	return -2;
}
