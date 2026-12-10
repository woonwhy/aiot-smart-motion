import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from common import ROOT, AXES, LABELS, WINDOW, FEATURES, features

def train():
    data=pd.read_csv(ROOT/'dataset'/'motion.csv')
    X=[];y=[];groups=[]
    for session,g in data.groupby('session',sort=False):
        if g.label.nunique()!=1: raise ValueError('Mixed labels in session')
        # Break windows at packet gaps / resets.
        for _,chunk in g.groupby(g.seq.diff().ne(1).cumsum(),sort=False):
            for i in range(0,len(chunk)-WINDOW+1,WINDOW):
                a=chunk.iloc[i:i+WINDOW][AXES].to_numpy(dtype=float)
                if np.isfinite(a).all(): X.append(features(a));y.append(g.label.iloc[0]);groups.append(session)
    sessions=pd.DataFrame({'group':groups,'label':y}).drop_duplicates()
    if any((sessions.label==label).sum()<5 for label in LABELS): raise ValueError('Collect at least 5 valid sessions per class')
    train_ids,test_ids=train_test_split(sessions.group,test_size=.4,random_state=42,stratify=sessions.label)
    X=np.asarray(X);y=np.asarray(y);groups=np.asarray(groups)
    tr=np.isin(groups,train_ids);te=np.isin(groups,test_ids)
    model=RandomForestClassifier(n_estimators=100,random_state=42,class_weight='balanced');model.fit(X[tr],y[tr]);pred=model.predict(X[te])
    report=f'Accuracy: {accuracy_score(y[te],pred):.4f}\n'+classification_report(y[te],pred,labels=LABELS,zero_division=0)+'\nConfusion matrix (stationary, moving, shaking):\n'+str(confusion_matrix(y[te],pred,labels=LABELS))
    print(report);(ROOT/'models').mkdir(exist_ok=True);(ROOT/'models'/'evaluation.txt').write_text(report);joblib.dump({'model':model,'features':FEATURES,'window':WINDOW},ROOT/'models'/'motion.joblib')
if __name__=='__main__':train()
