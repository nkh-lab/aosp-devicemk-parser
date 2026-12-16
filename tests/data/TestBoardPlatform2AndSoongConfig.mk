# Coment line

# is-board-platform2: $(1) matches the board
ifneq (,$(call is-board-platform2,PLATFORM2))
  include include-path/OK1.mk
else
  include include-path/NOK2.mk
endif

# is-board-platform2: $(1) does not match the board
ifeq (,$(call is-board-platform2,PLATFORM1))
  include include-path/OK3.mk
else
  include include-path/NOK4.mk
endif

# is-board-platform2: the build variable is treated as a list
ifneq (,$(call is-board-platform2,PLATFORM1 PLATFORM2))
  include include-path/OK5.mk
else
  include include-path/NOK6.mk
endif

# soong_config_get: namespace and variable exist
ifeq (CONFIG_VALUE,$(call soong_config_get,test_ns,test_var))
  include include-path/OK7.mk
else
  include include-path/NOK8.mk
endif

# soong_config_get: namespace or variable does not exist
ifeq (,$(call soong_config_get,test_ns,missing_var))
  include include-path/OK9.mk
else
  include include-path/NOK10.mk
endif

# soong_config_append: only consumed by Soong, appends nothing to the output
TEST_APPEND_RESULT := $(call soong_config_append,test_ns,test_list,a b)
ifeq (,$(TEST_APPEND_RESULT))
  include include-path/OK11.mk
else
  include include-path/NOK12.mk
endif
