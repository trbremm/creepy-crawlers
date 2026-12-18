"""Private offline forks of the existing Atlas checkpoints."""
from .partner_atlas_memory import HOME, read as read_atlas
from .partner_thump import CORE, genes, replay, digest, load, save


def read(path, name):
    doc=load(path)
    checksum=doc.pop("checksum")
    if (checksum!=digest(doc) or doc["core"]!=CORE or doc["genome"]!=genes.write(name)
            or not {"motionAtlas","voice","thump"}<=doc["state"].keys()):
        raise ValueError("Invalid thump checkpoint")
    return genes.grow(doc["genome"]),doc["state"]


def stage(source,folder):
    folder.mkdir(exist_ok=False)
    for name,file in (("spark","yin.json"),("yang","yang.json")):
        old,state=read_atlas(source/file,name)
        genome=genes.write(name)
        board=genes.grow(genome)
        initial=replay(CORE,board,[],state)["state"]
        doc=dict(core=CORE,genome=genome,parent=load(source/file)["checksum"],state=initial)
        save(folder/file,dict(doc,checksum=digest(doc)))
        restored,memory=read(folder/file,name)
        packet=dict(t=0,light=0,velocity=[0,0],ports=dict(velocity=[0,0],
                    applied_roll=[0,0],accelerometer=[0,0,1]))
        check=replay(CORE,restored,[packet],memory)
        check["rows"][0].pop("thump")
        check["state"].pop("thump")
        if check!=replay("partner_atlas",old,[packet],state):
            raise ValueError("Inherited state mismatch")
        print(file,"verified")


if __name__=="__main__":
    stage(HOME/"partner-atlas-01",next(HOME/f"partner-thump-{i:02}" for i in range(1,1000)
          if not (HOME/f"partner-thump-{i:02}").exists()))
