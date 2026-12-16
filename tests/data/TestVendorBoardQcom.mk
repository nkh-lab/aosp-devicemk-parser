# Coment line

# The board is in QCOM_BOARD_PLATFORMS, so the function returns "true"
ifneq (,$(call is-vendor-board-qcom))
  include include-path/OK1.mk
else
  include include-path/NOK2.mk
endif

ifeq ($(call is-vendor-board-qcom),true)
  include include-path/OK3.mk
else
  include include-path/NOK4.mk
endif

ifeq (,$(call is-vendor-board-qcom))
  include include-path/NOK5.mk
else
  include include-path/OK6.mk
endif

# No arguments and no whitespace around the call, like in the vendor tree
ifneq (,$(call is-vendor-board-qcom))
  include include-path/OK7.mk
endif
