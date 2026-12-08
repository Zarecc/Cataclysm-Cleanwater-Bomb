import re, sys
def edit(path, subs):
    s = open(path, encoding='utf-8').read()
    for old, new in subs:
        assert s.count(old) == 1, f"{path}: expected 1 match for {old[:40]!r}, got {s.count(old)}"
        s = s.replace(old, new)
    open(path, 'w', encoding='utf-8').write(s)
    print("patched", path)

HELPER = '''static bool needupdate = false;
// Optional present-rate cap.  Turn-based play does not need a high refresh
// rate, and presenting constantly keeps a CPU core busy even while idle.
static uint32_t present_interval()
{
    const int cap = get_option<int>( "RENDER_FPS_CAP" );
    if( cap <= 0 ) {
        return interval;
    }
    return std::max<uint32_t>( interval, 1000u / static_cast<uint32_t>( cap ) );
}'''

edit('src/sdltiles.cpp', [
    ('static bool needupdate = false;', HELPER),
    ('uint32_t effective_interval = interval;',
     'uint32_t effective_interval = present_interval();'),
    ('s.present_ms = ms_until_elapsed_reaches( lastupdate, now, interval );',
     's.present_ms = ms_until_elapsed_reaches( lastupdate, now, present_interval() );'),
    ('t.present_interval = interval;',
     't.present_interval = present_interval();'),
])

OPT = '''        add( "COLORED_LIGHTING", page_id, to_translation( "Colored lighting" ),
             to_translation( "Tint map tiles with the color of light sources.  If disabled, lights still illuminate the same area, but do not recolor it.  Applies to Classic, Smooth and Smooth filtered lighting." ),
             true, COPT_CURSES_HIDE );
'''
OPT_NEW = OPT + '''
        add( "RENDER_FPS_CAP", page_id, to_translation( "Present rate cap" ),
             to_translation( "Maximum number of frames drawn per second.  0 means no cap.  Lower values reduce CPU load and power use; turn-based play does not need a high rate." ),
             0, 120,
#if defined(__ANDROID__)
             15
#else
             0
#endif
           );
'''
edit('src/options.cpp', [(OPT, OPT_NEW)])
print("OK")
