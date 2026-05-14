#include "../include/Poly.h"

 //generate a random poly with degree of size-1
Poly::Poly(const long& size)
{
    m_size = size;
    m_data = new ZZ[size];
    for(int i = 0; i < size; i++)
    {
        m_data[i] = RandomBnd(100);
    }
}

//generate a random poly with degree of size-1 and all value is 'value'
Poly::Poly(const long& size, const ZZ& value)
{
    m_size = size;
    m_data = new ZZ[size];
    for(int i = 0; i < size; i++)
    {
        m_data[i] = value;
    }
}

Poly::Poly(ZZ *data, const long& size)
{
    m_data = new ZZ[size];
    m_size = size;
    for(int i = 0; i < size; i++)
    {
        m_data[i] = data[i];
    }
}

Poly::Poly(const Poly& poly)
{
    m_data = new ZZ[poly.m_size];
    m_size = poly.m_size;
    for(int i = 0; i < m_size; i++)
    {
        m_data[i] = poly.m_data[i];
    }
}

Poly::~Poly()
{
    delete[] m_data;
}

Poly& Poly::operator=(const Poly& poly)
{
    if(m_data != nullptr);
        delete[] m_data;
    m_data = new ZZ[poly.m_size];
    m_size = poly.m_size;
    for(int i = 0; i < m_size; i++)
    {
        m_data[i] = poly.m_data[i];
    }
    return *this;
}

ZZ& Poly::operator[](const long& index)
{
    if(index >= m_size)
    {
        cout << "Poly: out of rang!" << endl;
        return m_data[m_size - 1];
    }
    else if(index < 0)
    {
        cout << "Poly: out of rang!" << endl;
        return m_data[0];
    }
    else
    {
        return m_data[index];
    }
}

const ZZ& Poly::operator[](const long& index)const
{
    if(index >= m_size)
    {
        cout << "Poly: out of rang!" << endl;
        return m_data[m_size - 1];
    }
    else if(index < 0)
    {
        cout << "Poly: out of rang!" << endl;
        return m_data[0];
    }
    else
    {
        return m_data[index];
    }
}

Poly Poly::operator*(const Poly& poly)
{
    long degree = m_size  + poly.m_size - 2;
    Poly result(degree + 1); 
    //result = new ZZ[degree + 1];
    for(int i = 0; i <= degree; i++)
    {
        result[i] = ZZ(0);
    }
    for(int i = 0; i <= degree; i++)
    {
        for(int j = 0; j <= i; j++)
        {
            if(j < m_size && i - j < poly.m_size)
            {
                result[i] += m_data[j] * poly[i - j];
            }
        }
    }
    return result;
}

ZZ Poly::calculate(const ZZ& x)const
{
    ZZ result = m_data[0];
    for(int i = 0; i < m_size - 1; i++)
    {
        result = result * x + m_data[i+1];
    }
    return result;
}

void Poly::print()
{
    cout << "{";
    for(int i = 0; i < m_size; i++)
    {
        if(i == m_size - 1)
        {
            cout << m_data[i] << "}" << endl;
        }
        else
        {
            cout << m_data[i] << ",";
        }
    }
}