"""Monthly: rebuild every table derived from the festival data so they cannot drift: combined history, prize effect, translators, children's strands,
language view, home-page totals, and the CLF press list. Each step is skipped (not fatal) if it cannot run.
Usage: python3 tools/rebuild_derived.py"""
import subprocess,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=R+'/tools'
for s in ('build_index','build_insights','build_translators','build_kids','add_clf_press','fix_author_flag','build_languages','build_home_stats','stamp'):
    r=subprocess.run(['python3',f'{T}/{s}.py'],cwd=R); print(('ok     ' if r.returncode==0 else 'FAILED '),s,flush=True)
