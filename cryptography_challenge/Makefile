.PHONY: build install uninstall clean

BINARY_NAME=siggy
INSTALL_PATH=$(HOME)/.local/bin
export GO111MODULE=on

build:
	go mod tidy
	go build -o $(BINARY_NAME) .

install: build
	mkdir -p $(INSTALL_PATH)
	cp $(BINARY_NAME) $(INSTALL_PATH)/$(BINARY_NAME)
	@echo "$(BINARY_NAME) installed to $(INSTALL_PATH)"
	@echo "Make sure $(INSTALL_PATH) is in your PATH"

uninstall:
	rm -f $(INSTALL_PATH)/$(BINARY_NAME)
	@echo "$(BINARY_NAME) removed from $(INSTALL_PATH)"

clean:
	rm -f $(BINARY_NAME)
	rm -rf keys
