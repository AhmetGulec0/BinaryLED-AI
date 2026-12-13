#pragma once
#include <stdint.h>
// True only for eight model-generated bits followed by EOS. No arithmetic fallback.
bool inferBinary(unsigned number, char output[9]);
unsigned runtimeWorkspaceBytes();
