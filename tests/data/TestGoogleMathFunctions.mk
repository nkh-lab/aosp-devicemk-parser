# Coment line

ifeq (true,$(call math_gt_or_eq,2,1))
  include include-path/OK1.mk
else
  include include-path/NOK2.mk
endif

ifneq (true,$(call math_gt_or_eq,1,2))
  include include-path/OK3.mk
else
  include include-path/NOK4.mk
endif

ifeq (true,$(call math_gt_or_eq,1,1))
  include include-path/OK5.mk
else
  include include-path/NOK6.mk
endif

# Build vars can be used as arguments
ifeq (true,$(call math_gt_or_eq,$(TEST_SHIPPING_API_LEVEL),34))
  include include-path/OK7.mk
else
  include include-path/NOK8.mk
endif

ifneq (true,$(call math_gt_or_eq,$(TEST_OLD_SHIPPING_API_LEVEL),34))
  include include-path/OK9.mk
else
  include include-path/NOK10.mk
endif

# math_max tests
ifeq (42,$(call math_max,42,5))
  include include-path/OK11.mk
else
  include include-path/NOK12.mk
endif

ifeq (42,$(call math_max,5,42))
  include include-path/OK13.mk
else
  include include-path/NOK14.mk
endif

ifeq (7,$(call math_max,7,7))
  include include-path/OK15.mk
else
  include include-path/NOK16.mk
endif

# Nested call as an argument: 36 >= math_max(30,40) is false
ifeq (,$(call math_gt_or_eq,$(TEST_SHIPPING_API_LEVEL),$(call math_max,30,40)))
  include include-path/OK17.mk
else
  include include-path/NOK18.mk
endif

# Nested call as an argument: 36 >= math_max(3,4) is true
ifeq (true,$(call math_gt_or_eq,$(TEST_SHIPPING_API_LEVEL),$(call math_max,3,4)))
  include include-path/OK19.mk
else
  include include-path/NOK20.mk
endif
