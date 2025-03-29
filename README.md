<!-- # Advanced-Linux-Understanding-and-Programming


> i print the mac adress from the directory 
> after decompile the hack_app i couild replicate the keygen function 


> for the next task i tired to enter anything then on ghidra i press the button 'S' then i searched for the string " " after that i saw where it is located on the code and figure out the if condention for verifying the key and i could patch the binary and filp the if condetion from JNZ to JZ and it works then i did that using the python script  -->
# Reverse Engineering and Keygen Patching

## Overview
This document details the process of analyzing a binary application (`hack_app`), extracting its key verification logic, and modifying the binary to bypass key verification. The steps involve decompilation, analysis using Ghidra, and patching the binary to alter its control flow.

---

## Prerequisites
<!-- Before proceeding, ensure you have the following tools installed: -->

- [Ghidra](https://ghidra-sre.org/) – A software reverse engineering framework.
- Python – For scripting and automation.
<!-- - A basic understanding of assembly language and control flow structures. -->

---

## Steps

### 1. Extracting MAC Address
- The first step was to extract the MAC address from the system directory. This step was essential as the application may be using the MAC address as part of the key verification logic.
- Run the following command to print the MAC address:
  ```sh
  cat /sys/class/net/enp1s0/address
  ```

### 2. Decompiling the `hack_app`
- The application was decompiled using Ghidra.
- After loading the binary into Ghidra, functions were analyzed to locate the key verification mechanism.
- The keygen function was identified and replicated.

### 3. Identifying the Key Verification Logic
- The application was executed, and random input was provided to the key prompt.
- Inside Ghidra, the **'S'** key was pressed to search for the relevant input validation string.
- The search led to a specific section in the code where the key was being verified.
- The key verification logic was structured using an `if` condition.

### 4. Patching the Binary
- The verification logic was based on a conditional jump instruction.
- The key comparison used **JNZ (Jump if Not Zero)**, meaning the application would reject incorrect keys.
- By modifying the binary, the **JNZ** instruction was changed to **JZ (Jump if Zero)**, effectively inverting the condition.
- This allowed any key to pass verification.
- I pressed **Ctrl+Shift+G** to updte the binary and **O** to save changes 
 
### 5. Automating the Process with Python
- After manually patching the binary, the process was automated using a Python script.
- The script modified the binary at the relevant instruction offset to replace `JNZ` with `JZ`.

### 6. Validating the Patch
- The patched binary was executed, and any input was accepted as a valid key.
- The success confirmed that the modification worked as expected.

---

<!-- ## Conclusion
This process demonstrated how to:
- Extract key information used in verification (MAC address).
- Decompile and analyze a binary using Ghidra.
- Identify and modify key verification logic.
- Patch a binary to bypass restrictions.
- Automate the patching process using Python.

⚠️ **Disclaimer:** This documentation is for educational purposes only. Unauthorized reverse engineering or tampering with software may violate legal agreements and laws. Always ensure you have permission before modifying any software. -->



![](screenshots/1.png)
![](screenshots/2.png)
![](screenshots/3.png)
![](screenshots/4.png)
![](screenshots/5.png)
![](screenshots/6.png)
![](screenshots/7.png)
![](screenshots/8.png)
![](screenshots/9.png)
![](screenshots/10.png)
![](screenshots/11.png)
![](screenshots/12.png)
![](screenshots/13.png)
![](screenshots/14.png)
![](screenshots/15.png)




<!-- https://www.youtube.com/watch?v=9wQYadLex8Y

https://www.doc-developpement-durable.org/file/Projets-informatiques/cours-&-manuels-informatiques/Linux/Linux%20Kernel%20Development,%203rd%20Edition.pdf

https://www.youtube.com/watch?v=_SnvdfejzQk&list=PLsI2APLEA9Eq6z8zUlOJrqmc5KBwLTV4A&index=4 -->


---


https://chat.deepseek.com/a/chat/s/78aa160e-9a9f-4cb8-bda4-107f3925342d

https://chat.deepseek.com/a/chat/s/6de32038-9233-42fd-b48f-dfea023fa77d

https://chat.deepseek.com/a/chat/s/7f2f8aa5-4aae-4979-8c89-47d3f3b211fc


https://www.youtube.com/watch?v=LyNyf3UM9Yc

strace 

https://www.youtube.com/watch?v=quQmdgIUCaU

https://www.youtube.com/watch?v=2AmP7Pse4U0

https://www.youtube.com/watch?v=bWMIpHVRFUo

how does linux run executable 

https://www.youtube.com/watch?v=WnqOhgI_8wA

https://www.youtube.com/watch?v=Lq9KXnU4_yE

https://www.youtube.com/watch?v=Os5cK0H8EOA

how to use ghidra to decompile

https://www.youtube.com/watch?v=fTGTnrgjuGA

https://www.youtube.com/watch?v=8U6JOQnOOkg

https://www.geeksforgeeks.org/strace-command-in-linux-with-examples/

https://gist.github.com/joulgs/c8a85bb462f48ffc2044dd878ecaa786

```bash
sudo add-apt-repository ppa:nrbrtx/libssl1
sudo apt update

sudo apt install libssl1.1

```