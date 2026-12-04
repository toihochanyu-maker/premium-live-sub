package com.premiumlivesub.android;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import android.view.Gravity;
public class MainActivity extends Activity {
 public void onCreate(Bundle b){super.onCreate(b); LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(32,48,32,32); TextView title=new TextView(this);title.setText("Premium Live Sub");title.setTextSize(26);root.addView(title); TextView status=new TextView(this);status.setText("Bản thử nghiệm Android — chưa hỗ trợ dịch trực tiếp");root.addView(status); Spinner mode=new Spinner(this);String[] modes={"Bản dịch","Bản gốc","Song ngữ"};mode.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,modes));mode.setSelection(getPreferences(0).getInt("mode",0));root.addView(mode);mode.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onNothingSelected(android.widget.AdapterView<?> p){} public void onItemSelected(android.widget.AdapterView<?> p,android.view.View v,int pos,long id){getPreferences(0).edit().putInt("mode",pos).apply();}});setContentView(root);}
}