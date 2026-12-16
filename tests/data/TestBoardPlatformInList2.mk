# Coment line

# The board is in the list, so the function returns "true"
ifneq (,$(call is-board-platform-in-list2,PLATFORM1 PLATFORM2 PLATFORM3))
  include include-path/OK1.mk
else
  include include-path/NOK2.mk
endif

ifeq (,$(call is-board-platform-in-list2,PLATFORM1 PLATFORM2 PLATFORM3))
  include include-path/NOK3.mk
else
  include include-path/OK4.mk
endif

# The board is not in the list
ifeq (,$(call is-board-platform-in-list2,PLATFORM1))
  include include-path/OK5.mk
else
  include include-path/NOK6.mk
endif

# Negated with a value
ifeq (true,$(call is-board-platform-in-list2,PLATFORM2))
  include include-path/OK7.mk
else
  include include-path/NOK8.mk
endif

# Build vars can be used as arguments
ifneq (,$(call is-board-platform-in-list2,$(TEST_BOARD_PLATFORM_LIST)))
  include include-path/OK9.mk
else
  include include-path/NOK10.mk
endif

ifneq (,$(call is-board-platform-in-list2,$(TEST_OTHER_BOARD_PLATFORM_LIST)))
  include include-path/NOK11.mk
else
  include include-path/OK12.mk
endif
