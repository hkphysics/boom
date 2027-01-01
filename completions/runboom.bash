# Bash completion for bin/runboom.py.
#
# Add to ~/.bashrc (adjust the path to the repository):
#   source /path/to/boom/completions/runboom.bash

_runboom_default_rootdir() {
    local source_dir=${BASH_SOURCE[0]%/*}
    [ "$source_dir" != "${BASH_SOURCE[0]}" ] || source_dir=.
    (cd -- "$source_dir/.." && pwd -P)
}

_runboom_models() {
    local rootdir=$1
    local datainp=$rootdir/datainp

    [ -d "$datainp" ] || return 0
    find "$datainp" -maxdepth 1 -type f -name '*.[0-9]*' \
        -printf '%f\n' |
        sed -E 's/\.[0-9]+$//' |
        sort -u
}

_runboom() {
    local cur=${COMP_WORDS[COMP_CWORD]}
    local rootdir=
    local arg positional=0
    local model
    local models

    for ((arg = 1; arg < COMP_CWORD; arg++)); do
        case ${COMP_WORDS[arg]} in
            --rootdir)
                ((arg++))
                rootdir=${COMP_WORDS[arg]:-}
                ;;
            --rootdir=*)
                rootdir=${COMP_WORDS[arg]#--rootdir=}
                ;;
            --maxrun)
                ((arg++))
                ;;
            --maxrun=*)
                ;;
            -*)
                ;;
            *)
                ((positional += 1))
                ;;
        esac
    done

    # Only the first positional argument (the model) is completed here.
    if ((positional > 0)); then
        COMPREPLY=()
        return 0
    fi

    if [ -z "$rootdir" ]; then
        rootdir=${BOOM_ROOT:-$(_runboom_default_rootdir)}
    fi

    COMPREPLY=()
    mapfile -t models < <(_runboom_models "$rootdir")
    for model in "${models[@]}"; do
        if [[ "$model" == "$cur"* ]]; then
            COMPREPLY+=("$model")
        fi
    done
}

complete -F _runboom runboom.py bin/runboom.py
