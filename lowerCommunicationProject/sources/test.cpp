#include <chrono>
#include "../include/Poly.h"
#include "../include/Client.h"
using namespace std;

void print(const ZZ* msg, const long size)
{
    cout << "======print======" << endl;
    for(int i = 0; i < size; i++)
    {
        cout << msg[i];
        if(i != size - 1)
        {
            cout << ", ";
        }
        else
        {
            cout << endl;
        }
    }
}
long cloudPRF(const long& key, const long& index)
{
    return key * index + 3;
}

void cloudServerRun(vector<ZZ>& encryptedPolySum, const  vector<vector<ZZ>> blindData, vector<vector<ZZ>>& encryptText, const vector<vector<ZZ>>& valueUsedToBlind,  const ZZ& g, const ZZ& n);
void clientsRun(vector<vector<ZZ>>& valueUsedToBlind, const vector<Client>& clients, const ZZ& n, const ZZ& g);
void queryerCaculateIntersection(const vector<ZZ>& encryptedPolySum, const Client& client, const ZZ& n, const ZZ& lambda, const ZZ& lambdaInverse);

const long clientNum = 5;
const long dataNum = 256;
const long k = 512;  //securrty parameter

int main()
{

    //generate clients and queryer
    vector<Client> clients(clientNum);
    vector<vector<ZZ>> encryptText(clientNum, vector<ZZ>(1, ZZ(0)));
    vector<vector<ZZ>> blindData(clientNum, vector<ZZ>(1, ZZ(0)));
    vector<vector<ZZ>> valueUsedToBlind(clientNum, vector<ZZ>(1, ZZ(0)));
    vector<ZZ> encryptedPolySum(dataNum + 1, ZZ(0));

    //outsources
    for(int i = 0; i < clientNum; i++)
    {
        if(i == clientNum - 1)
        {
            clients[i] = Client(dataNum / 2);
        }
        else
        {
            clients[i] = Client(dataNum * i / (clientNum - 1));
        }
        encryptText[i].resize(clients[i].getPoly()->m_size);
        blindData[i].resize(clients[i].getPoly()->m_size);
        valueUsedToBlind[i].resize(clients[i].getPoly()->m_size);
        for(int j = 0; j < blindData[i].size(); j++)
        {
            blindData[i][j] = clients[i].getPoly()->m_data[j] + clients[i].PRF(cloudPRF, j);
        }
    }

    //generate public key and secret key
    ZZ p,  q,  n,  phi,  lambda,  g,  lambdaInverse;
    keyGeneration(p,  q,  n,  phi,  lambda,  g,  lambdaInverse, k);

    auto start_clients = chrono::high_resolution_clock::now();
    clientsRun(valueUsedToBlind, clients, n, g);
    auto stop_clients = chrono::high_resolution_clock::now();
    auto duration_clients = chrono::duration_cast<chrono::milliseconds>(stop_clients - start_clients).count();
    cout << "-----The total running time of clients: " << duration_clients << "ms." << endl;
    cout << "-----The single running time of client: " << duration_clients / clientNum << "ms." << endl;

    auto start_cloud = chrono::high_resolution_clock::now();
    cloudServerRun(encryptedPolySum, blindData, encryptText, valueUsedToBlind, g, n);
    auto stop_cloud = chrono::high_resolution_clock::now();
    auto duration_cloud = chrono::duration_cast<chrono::milliseconds>(stop_cloud - start_cloud).count();
    cout << "-----The total running time of cloud: " << duration_cloud << "ms." << endl;

    auto start_caculateIntesection = chrono::high_resolution_clock::now();
    queryerCaculateIntersection(encryptedPolySum, clients[clientNum - 1], n, lambda, lambdaInverse);
    auto stop_caculateIntesection = chrono::high_resolution_clock::now();
    auto duration_caculateIntesection = chrono::duration_cast<chrono::milliseconds>(stop_caculateIntesection - start_caculateIntesection).count();
    cout << "-----The total running time of caculateIntesection: " << duration_caculateIntesection << "ms." << endl;
    
    return 0;
}

void cloudServerRun(vector<ZZ>& encryptedPolySum, const  vector<vector<ZZ>> blindData, vector<vector<ZZ>>& encryptText, const vector<vector<ZZ>>& valueUsedToBlind, const ZZ& g, const ZZ& n)
{
    //encrypt blind data
    for(int i = 0; i < blindData.size(); i++)
    {
        for(int j = 0; j < blindData[i].size(); j++)
        {
            encryptText[i][j] = encrypt(blindData[i][j], n, g);
        }
    }

    long rc = RandomBnd(100) + 1;
    for(int j = 0; j < dataNum + 1; j++)
    {
        encryptedPolySum[j] = encrypt(ZZ(0), n, g);
        for(int i = 0; i < encryptText.size(); i++)
        {
            if(j < encryptText[i].size())
            {
                ZZ result1, result2;
                homomorphicMul(result1, valueUsedToBlind[i][j], ZZ(-1), n); 
                homomorphicAdd(result2, encryptText[i][j], result1, n); //remove blind value
                if(i != encryptText.size() - 1)
                {
                    homomorphicAdd(encryptedPolySum[j], encryptedPolySum[j], result2, n);
                }
                else
                {
                    ZZ result3;
                    homomorphicMul(result3, result2, ZZ(rc), n); 
                    homomorphicAdd(encryptedPolySum[j], encryptedPolySum[j], result3, n);
                }
            }
        }
    }
}
void clientsRun(vector<vector<ZZ>>& valueUsedToBlind, const vector<Client>& clients, const ZZ& n, const ZZ& g)
{
    for(int i = 0; i < clientNum; i++)
    {
        for(int j = 0; j < clients[i].getPoly()->m_size; j++)
        {
            valueUsedToBlind[i][j] = encrypt(ZZ(clients[i].PRF(cloudPRF, j)), n, g);
        }
    }
}
void queryerCaculateIntersection(const vector<ZZ>& encryptedPolySum, const Client& client, const ZZ& n, const ZZ& lambda, const ZZ& lambdaInverse)
{
    ZZ decryptPolySum[encryptedPolySum.size()];
    for(int i = 0; i < encryptedPolySum.size(); i++)  //decrypt poly
    {
        decryptPolySum[i] = decrypt(encryptedPolySum[i], n, lambda, lambdaInverse);
    }
    Poly poly(decryptPolySum, encryptedPolySum.size());
    //cout << "intesection : { ";
    long intesectionNum = 0;
    for(int i = 0; i < client.getSize(); i++)
    {
        if(poly.calculate(client.getData()[i]) == 0)
        {
            intesectionNum++;
            //cout << client.getData()[i] << "  ";
        }
    }
    //cout << " }" << endl;
    cout << "intesection num: " << intesectionNum << endl;
}
