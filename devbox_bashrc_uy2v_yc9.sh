
export TERM=xterm
HISTSIZE=1000
HISTFILESIZE=2000
HISTCONTROL=ignoreboth

PS1='\[\033[32m\]\u\[\033[0m\]@\[\033[34m\]localhost\[\033[0m\]:\[\033[36m\]\w\[\033[0m\]\$ '

if [ -x /usr/bin/dircolors ]; then
    alias ls='ls --color=auto'
    alias grep='grep --color=auto'
fi

alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CF'
