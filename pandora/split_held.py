from .split_train import ROOT, Exam, recipe, train

HELD = tuple((i,i%2) for i in range(1771,1777))

if __name__=="__main__":
    train(ROOT/"checkpoints",HELD,recipe(),continuation=Exam)
