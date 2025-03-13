import torch
import torch.nn as nn
import torchvision
from Demos.win32cred_demo import target
from torch.utils.data import DataLoader
Img_Size=[1,28,28]

class Generator(nn.Module):
    def __init__(self):
        super(Generator, self).__init__()
        pass
        self.model=nn.Sequential(
            nn.Linear(torch.prod(Img_Size,dtype=torch.int32),64),
            nn.ReLU(inplace=True),
            nn.Linear(64, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, 256),
            nn.ReLU(inplace=True),
            nn.Linear(256, 512),
            nn.ReLU(inplace=True),
            nn.Linear(512, 1024),
            nn.ReLU(inplace=True),
            nn.Linear(1024,torch.prod(Img_Size,dtype=torch.int32) ),
            nn.Tanh(),
        )
    def forward(self,z):
        # z is the input noise batchsize,1,28,28
        output=self.model(z)
        img=output.reshape(z.shape[0],*Img_Size)
        return img





class Discriminator(nn.Module):
    def __init__(self):
        super(Discriminator, self).__init__()
        self.model=nn.Sequential(
            nn.Linear(torch.prod(Img_Size,dtype=torch.int32),1024),
            nn.ReLU(inplace=True),
            nn.Linear(1024, 512),
            nn.ReLU(inplace=True),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, 1),
            nn.Sigmoid(),
        )

    def forward(self,img):
        prob=self.model(img.reshape(img.shape[0],-1))
        return prob


train_data = torchvision.datasets.MNIST(
    root='MNIST',
    train=True,
    transform=torchvision.transforms.Compose(
        [torchvision.transforms.Resize(28),
         torchvision.transforms.ToTensor(),
         torchvision.transforms.Normalize(mean=[0.5], std=[0.5])]
    ),
    download=True
)

data_loader = DataLoader(train_data, batch_size=64, shuffle=True)

generator=Generator()

discriminator = Discriminator()
g_optimizer=torch.optim.Adam(generator.parameters(),lr=0.0001)
d_optimizer=torch.optim.Adam(discriminator.parameters(),lr=0.0001)

loss_function=nn.BCELoss()

batchSize=64

latent_dim=64

for epoch in range(100):
    for i,minibatch in enumerate(data_loader):
        imgs,_=minibatch
        z=torch.randn(batchSize,latent_dim)
        predImg = generator(z)
        Prex=discriminator(predImg)
        g_optimizer.zero_grad()
        target=torch.ones(batchSize,1)
        g_loss=loss_function(Prex,target)
        g_loss.backward()
        g_optimizer.step()

        target=torch.ones(batchSize,1)
        d_optimizer.zero_grad()
        prex=discriminator(imgs)
        d_loss =0.5* loss_function(prex, target)+0.5*loss_function(discriminator(predImg.detach()),torch.ones(batchSize,1))
        d_loss.backward()
        d_optimizer.step()

        if(i%1000==0):
            for ind ,img in enumerate(predImg):
                torchvision.utils.save_image(img,f"output/{epoch}_{i}_{ind}.png")
