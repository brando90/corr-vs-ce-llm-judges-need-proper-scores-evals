import re,glob,json
terms={'brier':r'brier','xent':r'cross[- ]?entropy|negative log|log[- ]?loss|\blog[- ]likelihood|\bNLL\b','rule':r'scoring rule|proper scor|strictly proper','rps':r'ranked probability|\bRPS\b|\bCRPS\b','calib':r'calibrat|\bECE\b','div':r'\bKL\b|kullback|jensen|\bJSD\b|total variation|wasserstein','corr':r'pearson|spearman|kendall','kappa':r"kappa|krippendorff|\bκ\b|\bα\b",'acc':r'accuracy|agreement|\bF1\b'}
out={}
for f in sorted(glob.glob('pdf/*.txt')):
    t=open(f,errors='ignore').read()
    # cut references
    m=[x.start() for x in re.finditer(r'\n\s*(References|REFERENCES|Bibliography)\s*\n',t)]
    body=t[:m[-1]] if m and m[-1]>len(t)*0.4 else t
    out[f]={k:len(re.findall(p,body,re.I)) for k,p in terms.items()}
    print(f.split('/')[1][:14].ljust(15),' '.join('%s=%d'%(k,v) for k,v in out[f].items()))
json.dump(out,open('scan_counts.json','w'),indent=1)
