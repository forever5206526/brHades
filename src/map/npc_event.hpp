// HadePanda NPC 事件類型定義
// 本檔案只放置事件列舉，避免 npc.hpp 與 pc.hpp 之間產生循環相依。

#ifndef NPC_EVENT_HPP
#define NPC_EVENT_HPP

#include <common/cbasetypes.hpp>

enum npce_event : uint8 {
	NPCE_LOGIN,
	NPCE_LOGOUT,
	NPCE_LOADMAP,
	NPCE_BASELVUP,
	NPCE_JOBLVUP,
	NPCE_DIE,
	NPCE_KILLPC,
	NPCE_KILLNPC,
	NPCX_ENTERMAP,
	NPCE_MAX
};

#endif // NPC_EVENT_HPP
