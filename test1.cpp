#include<iostream>
using namespace std;
int main()
{
	int i1, t1, i2, t2,a1,b1,res1,n;
	double a2, b2, res2;
	t1 = 100000;
	t2 = t1;
	cin >> n;
	while (t1--)
	{
		res1 = 1;
		for (i1 = 1;i1 < n;i1++)
		{
			res1 *= i1;
		}
	}
	while (t2--)
	{
		res2 = 1;
		for (i2 = 1;i2 < n;i2++)
		{
			res2 *= i2;
		}
	}
	return 0;
}