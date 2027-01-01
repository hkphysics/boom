# Fish completion for bin/runboom.py.
#
# Source this file from ~/.config/fish/config.fish:
#   source /path/to/boom/completions/runboom.fish

function __runboom_default_rootdir
    printf '%s\n' (dirname (dirname (status filename)))
end

function __runboom_models
    set -l rootdir $argv[1]
    set -l datainp "$rootdir/datainp"

    if test -d $datainp
        find $datainp -maxdepth 1 -type f -name '*.[0-9]*' -printf '%f\n' |
            sed -E 's/\.[0-9]+$//' |
            sort -u
    end
end

function __runboom_complete
    set -l tokens (commandline -opc)
    set -l current (commandline -ct)
    set -l rootdir
    set -l positional 0
    set -l count (count $tokens)
    set -l i 2

    while test $i -le $count
        set -l token $tokens[$i]
        switch $token
            case --rootdir
                set i (math $i + 1)
                set rootdir $tokens[$i]
            case --rootdir=*
                set rootdir (string replace --regex '^--rootdir=' '' $token)
            case --maxrun
                set i (math $i + 1)
            case --maxrun=\*
                # Skip the option itself; its value is skipped on the next pass.
            case -\*
                # Skip unknown options; their values will be positional arguments.
            case '*'
                set positional (math $positional + 1)
        end
        set i (math $i + 1)
    end

    # Only the first positional argument (the model) is completed here.
    if test $positional -ne 0
        return 0
    end

    if test -z "$rootdir"
        if test -n "$BOOM_ROOT"
            set rootdir $BOOM_ROOT
        else
            set rootdir (__runboom_default_rootdir)
        end
    end

    for model in (__runboom_models "$rootdir")
        if string match -q -- "$current*" "$model"
            echo "$model"
        end
    end
end

complete -c runboom.py -d 'Run BOOM through stages' -f -a '(__runboom_complete)'
complete -c bin/runboom.py -d 'Run BOOM through stages' -f -a '(__runboom_complete)'
