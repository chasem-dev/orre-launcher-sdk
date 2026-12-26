#include "orre_game.h"

/* The starter keeps the native field. Register more levels and supply callbacks
 * as you replace its world. The registry owns the current level. */
static int enter(int key, const char *entrance) {
    (void)entrance;
    return key == 0;
}
static const OrreLevel levels[] = {{"title", 0, enter}};
const OrreGame *orre_game(void) {
    static const OrreGame game = {
        .api = ORRE_GAME_API, .size = sizeof(OrreGame), .id = ORRE_GAME_ID,
        .levels = levels, .count = sizeof levels / sizeof *levels, .start = "title"
    };
    return &game;
}
