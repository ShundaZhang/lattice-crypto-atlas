"""Exact, public toy arithmetic. Not ML-KEM/Falcon or a production LLL library."""
from fractions import Fraction as F
import json

def negacyclic_mul(a,b,q=None):
 n=len(a);out=[0]*n
 assert len(b)==n
 for i,x in enumerate(a):
  for j,y in enumerate(b):out[(i+j)%n]+=(-1 if i+j>=n else 1)*x*y
 return [x%q for x in out] if q else out

def shift_x(a):return [-a[-1],*a[:-1]]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def gso(b):
 stars=[];mu=[[F(0) for _ in b] for _ in b]
 for i,row in enumerate(b):
  v=list(map(F,row))
  for j,u in enumerate(stars):
   mu[i][j]=F(dot(row,u),dot(u,u));v=[x-mu[i][j]*y for x,y in zip(v,u)]
  if not dot(v,v):raise ValueError('dependent basis')
  stars.append(v)
 return stars,mu

def lll(basis,delta=F(3,4)):
 b=[list(row) for row in basis];n=len(b);u=[[int(i==j) for j in range(n)] for i in range(n)];trace=[];k=1
 while k<n:
  for j in range(k-1,-1,-1):
   stars,mu=gso(b);r=round(mu[k][j])
   if r:
    b[k]=[x-r*y for x,y in zip(b[k],b[j])];u[k]=[x-r*y for x,y in zip(u[k],u[j])]
    trace.append({'operation':'size-reduce','row':k,'by':j,'multiple':r,'basis':[x[:] for x in b]})
  stars,mu=gso(b)
  if delta*dot(stars[k-1],stars[k-1])<=dot(stars[k],stars[k])+mu[k][k-1]**2*dot(stars[k-1],stars[k-1]):k+=1
  else:
   b[k],b[k-1]=b[k-1],b[k];u[k],u[k-1]=u[k-1],u[k]
   trace.append({'operation':'swap','basis':[x[:] for x in b]});k=max(k-1,1)
 return b,u,trace

def examples():
 A=[[[3,2],[5,1]],[[4,1],[2,3]]];s=[[1,1],[1,-1]];error=[[1,0],[0,-1]]
 t=[]
 for row,e in zip(A,error):
  products=[negacyclic_mul(a,b) for a,b in zip(row,s)]
  t.append([(sum(x[j] for x in products)+e[j])%17 for j in range(2)])
 b,u,trace=lll([[4,1],[7,2]])
 shifted=[1,-1,2,3];states=[shifted]
 for i in range(8):shifted=shift_x(shifted);states.append(shifted)
 return {'scope':'Public synthetic examples; no production keys or security claims','module_t':t,'ntru':{'q':17,'f':2,'g':3,'f_inverse':pow(2,-1,17),'h':3*pow(2,-1,17)%17},'lll_row_basis':b,'lll_transform_U':u,'lll_trace':trace,'negacyclic_states':states}

if __name__=='__main__':print(json.dumps(examples(),indent=2))
